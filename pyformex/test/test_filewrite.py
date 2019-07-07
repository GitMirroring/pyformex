from pyformex.filewrite import *
from pyformex.fileread import *

M = Mesh(eltype='quad4').convert('tri3-u')

pf.verbose(1,"\n===> Writing uncompressed files")

writeOFF('test_filewrite.off', M)
writeOBJ('test_filewrite.obj', M)
writePLY('test_filewrite.ply', M)
writeGTS('test_filewrite.gts', M.toSurface())
writeSTL('test_filewrite.stl', M.toFormex())
writeSTL('test_filewrite_binary.stl', M.toFormex(), binary=True)
writeGeomFile('test_filewrite.pgf', [M])
savePZF('test_filewrite.pzf', mesh=M)

pf.verbose(1,"\n===> Writing compressed files")

writeOFF('test_filewrite.off.gz', M)
writeOBJ('test_filewrite.obj.gz', M)
writePLY('test_filewrite.ply.gz', M)
writeGTS('test_filewrite.gts.gz', M.toSurface())
writeSTL('test_filewrite.stl.gz', M.toFormex())
writeSTL('test_filewrite_binary.stl.gz', M.toFormex(), binary=True)
writeGeomFile('test_filewrite.pgf.gz', [M])
# !! PZF is a zip, no further compressing needed

pf.verbose(1,"\n===> Reading back uncompressed files")

readOFF('test_filewrite.off')
#readOBJ('test_filewrite.obj')
#readPLY('test_filewrite.ply')
readGTS('test_filewrite.gts')
readSTL('test_filewrite.stl')
readSTL('test_filewrite_binary.stl')
readGeomFile('test_filewrite.pgf')
loadPZF('test_filewrite.pzf')

pf.verbose(1,"\n===> Reading back compressed files")

readOFF('test_filewrite.off.gz')
#readOBJ('test_filewrite.obj.gz')
#readPLY('test_filewrite.ply.gz')
readGTS('test_filewrite.gts.gz')
readSTL('test_filewrite.stl.gz')
readSTL('test_filewrite_binary.stl.gz')
readGeomFile('test_filewrite.pgf.gz')
# !! PZF is a zip, no further compressing needed
