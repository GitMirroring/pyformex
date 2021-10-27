#
##
##  This file is part of pyFormex 2.6  (Wed Aug 11 17:16:04 CEST 2021)
##  pyFormex is a tool for generating, manipulating and transforming 3D
##  geometrical models by sequences of mathematical operations.
##  Home page: http://pyformex.org
##  Project page:  http://savannah.nongnu.org/projects/pyformex/
##  Copyright 2004-2021 (C) Benedict Verhegghe (bverheg@gmail.com)
##  Distributed under the GNU General Public License version 3 or later.
##
##  This program is free software: you can redistribute it and/or modify
##  it under the terms of the GNU General Public License as published by
##  the Free Software Foundation, either version 3 of the License, or
##  (at your option) any later version.
##
##  This program is distributed in the hope that it will be useful,
##  but WITHOUT ANY WARRANTY; without even the implied warranty of
##  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
##  GNU General Public License for more details.
##
##  You should have received a copy of the GNU General Public License
##  along with this program.  If not, see http://www.gnu.org/licenses/.
##
#

#
# This is a modification of the pyvista/pyacvd extension module
# from https://github.com/pyvista/pyacvd.
# It was modified to not use pyvista or vtk data structures,
# but directly use the pyFormex data instead.
#
# The original pyvista/pyacvd is distributed under the MIT license
#
# MIT License
#
# Copyright (c) 2017-2021 The PyVista Developers
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#

# cython: language_level=3
# cython: boundscheck=False
# cython: wraparound=False
# cython: cdivision=True

from libc.math cimport sqrt

import numpy as np
cimport numpy as np

import time
import ctypes

from libcpp.vector cimport vector
from libcpp cimport bool as bool_t
from libc.stdint cimport int64_t
ctypedef unsigned char uint8


def cluster(int [:, ::1] neighbors, int [::1] nneigh,
            int nclus, float [::1] area,
            float [:, ::1] cent, int [:, ::1] edges, int maxiter,
            debug=False, int iso_try=10):
    """ Python interface function for cluster optimization """
    cdef int i

    # Initialize clusters
    cdef int npoints = nneigh.shape[0]
    cdef int [::1] clusters = np.empty(npoints, ctypes.c_int)
    clusters [:] = -1

    cdef int [:, ::1] items = np.empty((2, npoints), ctypes.c_int)
    if debug:
        tstart = time.time()
        print('Initializing clusters')
    init_clusters(clusters, neighbors, nneigh, area, nclus, items)

    if debug:
        print('Clusters initialized')
        print(time.time() - tstart)

    # Eliminat null clusters by growing existing null clusters
    if debug:
        tstart = time.time()
        print('Growing null clusters')
    grow_null(edges, clusters)
    if debug:
        print('Null grown')
        print(time.time() - tstart)

    # Assign any remaining clusters to 0 (just in case null clusters fails)
    for i in range(npoints):
        if clusters[i] == -1:
            clusters[i] = 0

    # Arrays for cluster centers, masses, and energies
    cdef float [:, ::1] sgamma = np.zeros((nclus, 3), dtype=np.float32)
    cdef float [::1] srho = np.zeros(nclus, dtype=np.float32)
    cdef float [::1] energy = np.empty(nclus, dtype=np.float32)

    # Compute initial masses of clusters
    for i in range(npoints):
        srho[clusters[i]] += area[i]
        sgamma[clusters[i], 0] += cent[i, 0]
        sgamma[clusters[i], 1] += cent[i, 1]
        sgamma[clusters[i], 2] += cent[i, 2]

    for i in range(nclus):
        energy[i] = (sgamma[i, 0]**2 + \
                     sgamma[i, 1]**2 + \
                     sgamma[i, 2]**2)/srho[i]

    if debug:
        print('Energy initialized')

    # Count number of clusters
    cdef int [::1] cluscount = np.bincount(clusters).astype(ctypes.c_int)

    # Initialize modified array
    cdef uint8 [::1] mod1 = np.empty(nclus, ctypes.c_uint8)
    cdef uint8 [::1] mod2 = np.empty(nclus, ctypes.c_uint8)

    # Optimize clusters
    if debug:
        print('Minimizing energy')
        tstart = time.time()

    minimize_energy(edges, clusters, area, sgamma, cent, srho, cluscount,
                    maxiter, energy, mod1, mod2)

    if debug:
        print('Energy Minimized')
        print(time.time() - tstart)


    # Identify isolated clusters here
    ndisc = null_disconnected(nclus, nneigh, neighbors, clusters)
    cdef int niter = 0
    while ndisc and niter < iso_try:

        if debug:
            print('Isolated cluster iteration {:d}'.format(niter))

        grow_null(edges, clusters)
        if debug:
            print('\tNull Grown')

        # Re optimize clusters
        minimize_energy(edges, clusters, area, sgamma, cent, srho, cluscount,
                       maxiter, energy, mod1, mod2)
        if debug:
            print('\tEnergy Minimized')

        # Check again for disconnected clusters
        for i in range(npoints):
            if clusters[i] == -1:
                clusters[i] = 0
        ndisc = null_disconnected(nclus, nneigh, neighbors, clusters)
        if debug:
            print('\tStill {:d} disconnected clusters'.format(ndisc))

        niter += 1

        if ndisc:
            grow_null(edges, clusters)

            # Check again for disconnected clusters
            for i in range(npoints):
                if clusters[i] == -1:
                    clusters[i] = 0

    # renumber clusters 0 to n
    nclus = renumber_clusters(clusters, npoints, nclus)
    return np.asarray(clusters), ndisc > 0, nclus


cdef int renumber_clusters(int [::1] clusters, int npoints, int nclus):
    """ renumbers clusters ensuring consecutive indexing """
    cdef uint8 [::1] assigned = np.zeros(nclus, ctypes.c_uint8)
    cdef int [::1] ref_arr = np.empty(nclus, ctypes.c_int)
    cdef int cnum
    cdef int c = 0
    for i in range(npoints):
        cnum = clusters[i]
        if assigned[cnum] == 0:
            assigned[cnum] = 1
            ref_arr[cnum] = c
            c += 1
        clusters[i] = ref_arr[cnum]

    return c


cdef void init_clusters(int [::1] clusters, int [:, ::1] neighbors,
                        int [::1] nneigh, float [::1] area, int nclus,
                        int [:, ::1] items) nogil:
    """ Initialize clusters"""

    cdef float tarea, new_area, carea
    cdef int item
    cdef int i, j, k, checkitem, c, c_prev
    cdef float ctarea
    cdef int lstind = 0
    cdef int npoints = area.shape[0]
    cdef int i_items_new, i_items_old

    # Total mesh size
    cdef float area_remain = 0
    for i in range(npoints):
        area_remain += area[i]

    # Assign clsuters
    ctarea = area_remain/nclus
    for i in range(nclus):
        # Get target area and reset current area
        tarea = area_remain - ctarea*(nclus - i - 1)
        carea = 0.0

        # Get starting index (the first free face in list)
        i_items_new = 0
        for j in range(lstind, npoints):
            if clusters[j] == -1:
                carea += area[j]
                items[i_items_new, 0] = j
                clusters[j] = i
                lstind = j
                break

        if j == npoints:
            break

        # While there are new items to be added
        c = 1
        while c:

            # reset items
            c_prev = c
            c = 0
            # swtich indices
            if i_items_new == 0:
                i_items_old = 0
                i_items_new = 1
            else:
                i_items_old = 1
                i_items_new = 0


            # progressively add neighbors
            for j in range(c_prev):
                checkitem = items[i_items_old, j]
                for k in range(nneigh[checkitem]):
                    item = neighbors[checkitem, k]

                    # check if the face is free
                    if clusters[item] == -1:
                        # if allowable, add to cluster
                        if area[item] + carea < tarea:
                            carea += area[item]
                            clusters[item] = i
                            items[i_items_new, c] = item
                            c += 1

        area_remain -= carea


def edge_id(int [:, ::1] neigh, int [::1] nneigh):
    """
    Convert neighbor connection array to unique edge array

    Parameters
    ----------
    neigh : np.ndarray
        Array containing the neighbors for each point at each row.
        Array is square and -1 indicates not used.

    nneigh : np.ndarray
        Array containing the number of valid connections for each point.

    Returns
    -------
    edges : np.ndarray
        Unique edges.
    """
    cdef int npoints = neigh.shape[0]
    cdef int maxnbr = neigh.shape[1]
    cdef int i, j, k, ind

    # copy neighbor array
    cdef int [:, ::1] temp_neighbor = np.empty((npoints, maxnbr), dtype=ctypes.c_int)
    for i in range(npoints):
        for j in range(maxnbr):
            temp_neighbor[i, j] = neigh[i, j]

    # Compute maximum possible number of edges
    cdef int maxedge = 0
    for i in range(npoints):
        maxedge += nneigh[i]

    # Generate edgess
    cdef int [:, ::1] temp_arr = np.empty((maxedge, 2), ctypes.c_int)

    cdef int c = 0
    for i in range(npoints):
        for j in range(nneigh[i]):
            if temp_neighbor[i, j] == -1:
                continue
            else:
                ind = neigh[i, j]
                temp_arr[c, 0] = i
                temp_arr[c, 1] = ind
                c += 1

            # remove this index in temporary neighbor array
            for k in range(nneigh[ind]):
                if temp_neighbor[ind, k] == i:
                    temp_neighbor[ind, k] = -1

    return np.asarray(temp_arr)[:c]


cdef void grow_null(int [:, ::1] edges, int [::1] clusters) nogil:
    """ Grow clusters to include null faces """
    cdef int i
    cdef int face_a, face_b, clusA, clusB, nchange

    nchange = 1
    while nchange > 0:
        nchange = 0
        # Determine edges that share two clusters
        for i in range(edges.shape[0]):
            # Get the two clusters sharing an edge
            face_a = edges[i, 0]
            face_b = edges[i, 1]
            clusA = clusters[face_a]
            clusB = clusters[face_b]

            # Check and immedtialy flip a cluster edge if one is part
            # of the null cluster
            if clusA == -1 and clusB != -1:
                clusters[face_a] = clusB
                nchange += 1
            elif clusB == -1 and clusA != -1:
                clusters[face_b] = clusA
                nchange += 1


cdef int null_disconnected(int nclus,  int [::1] nneigh,  int [:, ::1] neigh,
                           int [::1] clusters):
    """ Removes isolated clusters """
    cdef int npoints = nneigh.shape[0]
    cdef uint8 [::1] ccheck = np.zeros(nclus, ctypes.c_uint8)
    cdef uint8 [::1] visited = np.zeros(npoints, ctypes.c_uint8)
    cdef uint8 [::1] visited_cluster = np.zeros(nclus, ctypes.c_uint8)
    cdef int [:, ::1] front = np.empty((2, npoints), np.int32)
    cdef int nclus_checked = 0
    cdef int lst_check = 0
    cdef int ind, index, ifound, cur_clus, c, i_front_old, i_front_new, j
    cdef int c_prev
    cdef int i = 0

    while nclus_checked < nclus:

        # seedpoint is first point available that has not been checked
        for i in range(lst_check, npoints):
            # if point and cluster have not been visited
            if not visited[i] and not visited_cluster[clusters[i]]:
                ifound = i
                lst_check = i
                nclus_checked += 1
                break

        # restart if reached the end of points
        if i == npoints - 1:
            break

        # store cluster data and check that this has been visited
        cur_clus = clusters[ifound]
        visited[ifound] = 1
        visited_cluster[cur_clus] = 1

        # perform front expansion
        i_front_new = 0
        front[i_front_new, 0] = ifound
        c = 1 # dummy init to start while loop
        while c > 0:

            # reset front
            c_prev = c
            c = 0
            # swtich indices
            if i_front_new == 0:
                i_front_old = 0
                i_front_new = 1
            else:
                i_front_old = 1
                i_front_new = 0

            for j in range(c_prev):
                ind = front[i_front_old, j]
                for i in range(nneigh[ind]):
                    index = neigh[ind, i]
                    if clusters[index] == cur_clus and not visited[index]:
                        front[i_front_new, c] = index
                        c += 1
                        visited[index] = 1


    # Finally, null any points that have not been visited
    cdef ndisc = 0
    for i in range(npoints):
        if not visited[i]:
            clusters[i] = -1
            ndisc += 1

    return ndisc


def minimize_energy(int [:, ::1] edges, int [::1] clusters, float [::1] area,
                    float [:, ::1] sgamma, float [:, ::1] cent, float [::1] srho,
                    int [::1] cluscount, int maxiter, float [::1] energy,
                    uint8 [::1] mod1, uint8 [::1] mod2):
    """ Minimize cluster energy"""
    cdef int face_a, face_b, clusA, clusB
    cdef float areaface_a, centA0, centA1, centA2
    cdef float areaface_b, centB0, centB1, centB2
    cdef float eA, eB, eorig, eAwB, eBnB, eAnA, eBwA
    cdef int nchange = 1
    cdef int niter = 0
    cdef int nclus = mod1.shape[0]
    cdef int nedge = edges.shape[0]
    cdef int i

    cdef int [1] nchange_arr

    # start all as modified
    for i in range(nclus):
        mod2[i] = 1

    tlast = 0
    while nchange > 0 and niter < maxiter:

        # Reset modification arrays
        for i in range(nclus):
            mod1[i] = mod2[i]
            mod2[i] = 0

        nchange = 0
        for i in range(nedge):
            # Get the two clusters sharing an edge
            face_a = edges[i, 0]
            face_b = edges[i, 1]
            clusA = clusters[face_a]
            clusB = clusters[face_b]

            # If edge shares two different clusters and at least one
            # has been modified since last iteration
            if clusA != clusB and (mod1[clusA] == 1 or mod1[clusB] == 1):
                # Verify that face can be removed from cluster
                if cluscount[clusA] > 1 and cluscount[clusB] > 1:

                    areaface_a = area[face_a]
                    centA0 = cent[face_a, 0]
                    centA1 = cent[face_a, 1]
                    centA2 = cent[face_a, 2]

                    areaface_b = area[face_b]
                    centB0 = cent[face_b, 0]
                    centB1 = cent[face_b, 1]
                    centB2 = cent[face_b, 2]

                    # Current energy
                    eorig =  energy[clusA] + energy[clusB]

                    # Energy with both items assigned to cluster A
                    eAwB = ((sgamma[clusA, 0] + centB0)**2 + \
                            (sgamma[clusA, 1] + centB1)**2 + \
                            (sgamma[clusA, 2] + centB2)**2)/(srho[clusA] + areaface_b)

                    eBnB = ((sgamma[clusB, 0] - centB0)**2 + \
                            (sgamma[clusB, 1] - centB1)**2 + \
                            (sgamma[clusB, 2] - centB2)**2)/(srho[clusB] - areaface_b)

                    eA = eAwB + eBnB

                    # Energy with both items assigned to clusterB
                    eAnA = ((sgamma[clusA, 0] - centA0)**2 + \
                            (sgamma[clusA, 1] - centA1)**2 + \
                            (sgamma[clusA, 2] - centA2)**2)/(srho[clusA] - areaface_a)

                    eBwA = ((sgamma[clusB, 0] + centA0)**2 + \
                            (sgamma[clusB, 1] + centA1)**2 + \
                            (sgamma[clusB, 2] + centA2)**2)/(srho[clusB] + areaface_a)

                    eB = eAnA + eBwA

                    # select the largest case (most negative)
                    if eA > eorig and eA > eB:
                        mod2[clusA] = 1
                        mod2[clusB] = 1

                        nchange += 1
                        # reassign
                        clusters[face_b] = clusA
                        cluscount[clusB] -= 1
                        cluscount[clusA] += 1

                        # Update cluster A mass and centroid
                        srho[clusA] += areaface_b
                        sgamma[clusA, 0] += centB0
                        sgamma[clusA, 1] += centB1
                        sgamma[clusA, 2] += centB2

                        srho[clusB] -= areaface_b
                        sgamma[clusB, 0] -= centB0
                        sgamma[clusB, 1] -= centB1
                        sgamma[clusB, 2] -= centB2

                        # Update cluster energy
                        energy[clusA] = eAwB
                        energy[clusB] = eBnB

                    # if the energy contribution of both to B is less than the original and to cluster A
                    elif eB > eorig and eB > eA:

                        # Show clusters as modifies
                        mod2[clusA] = 1
                        mod2[clusB] = 1
                        nchange += 1

                        # reassign
                        clusters[face_a] = clusB
                        cluscount[clusA] -= 1
                        cluscount[clusB] += 1

                        # Add item A to cluster A
                        srho[clusB] += areaface_a
                        sgamma[clusB, 0] += centA0
                        sgamma[clusB, 1] += centA1
                        sgamma[clusB, 2] += centA2

                        # Remove item A from cluster A
                        srho[clusA] -= areaface_a
                        sgamma[clusA, 0] -= centA0
                        sgamma[clusA, 1] -= centA1
                        sgamma[clusA, 2] -= centA2

                        # Update cluster energy
                        energy[clusA] = eAnA
                        energy[clusB] = eBwA

                elif cluscount[clusA] > 1:

                    areaface_a = area[face_a]
                    centA0 = cent[face_a, 0]
                    centA1 = cent[face_a, 1]
                    centA2 = cent[face_a, 2]

                    # Current energy
                    eorig =  energy[clusA] + energy[clusB]

                    # Energy with both items assigned to clusterB
                    eAnA = ((sgamma[clusA, 0] - centA0)**2 + \
                            (sgamma[clusA, 1] - centA1)**2 + \
                            (sgamma[clusA, 2] - centA2)**2)/(srho[clusA] - areaface_a)

                    eBwA = ((sgamma[clusB, 0] + centA0)**2 + \
                            (sgamma[clusB, 1] + centA1)**2 + \
                            (sgamma[clusB, 2] + centA2)**2)/(srho[clusB] + areaface_a)

                    eB = eAnA + eBwA

                    # Compare energy contributions
                    if eB > eorig:

                        # Flag clusters as modified
                        mod2[clusA] = 1
                        mod2[clusB] = 1
                        nchange += 1

                        # reassign
                        clusters[face_a] = clusB
                        cluscount[clusA] -= 1
                        cluscount[clusB] += 1

                        # Add item A to cluster A
                        srho[clusB] += areaface_a
                        sgamma[clusB, 0] += centA0
                        sgamma[clusB, 1] += centA1
                        sgamma[clusB, 2] += centA2

                        # Remove item A from cluster A
                        srho[clusA] -= areaface_a
                        sgamma[clusA, 0] -= centA0
                        sgamma[clusA, 1] -= centA1
                        sgamma[clusA, 2] -= centA2

                        # Update cluster energy
                        energy[clusA] = eAnA
                        energy[clusB] = eBwA


                elif cluscount[clusB] > 1:

                    areaface_b = area[face_b]
                    centB0 = cent[face_b, 0]
                    centB1 = cent[face_b, 1]
                    centB2 = cent[face_b, 2]

                    # Current energy
                    eorig =  energy[clusA] + energy[clusB]

                    # Energy with both items assigned to cluster A
                    eAwB = ((sgamma[clusA, 0] + centB0)**2 + \
                            (sgamma[clusA, 1] + centB1)**2 + \
                            (sgamma[clusA, 2] + centB2)**2)/(srho[clusA] + areaface_b)

                    eBnB = ((sgamma[clusB, 0] - centB0)**2 + \
                            (sgamma[clusB, 1] - centB1)**2 + \
                            (sgamma[clusB, 2] - centB2)**2)/(srho[clusB] - areaface_b)

                    eA = eAwB + eBnB

                    # If moving face B reduces cluster energy
                    if eA > eorig:

                        mod2[clusA] = 1
                        mod2[clusB] = 1

                        nchange+=1
                        # reassign
                        clusters[face_b] = clusA
                        cluscount[clusB] -= 1
                        cluscount[clusA] += 1

                        # Update cluster A mass and centroid
                        srho[clusA] += areaface_b
                        sgamma[clusA, 0] += centB0
                        sgamma[clusA, 1] += centB1
                        sgamma[clusA, 2] += centB2

                        srho[clusB] -= areaface_b
                        sgamma[clusB, 0] -= centB0
                        sgamma[clusB, 1] -= centB1
                        sgamma[clusB, 2] -= centB2

                        # Update cluster energy
                        energy[clusA] = eAwB
                        energy[clusB] = eBnB

        niter += 1
