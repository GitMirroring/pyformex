from pyformex.plugins.abq_inp import Material, Part, Instance, Root, Assembly, Step


def main():

    from pyformex.simple import sphere

    rubber = Material('RUBBER')
    rubber.density(1e-3)
    rubber.hyperelastic('neo hooke', [1., 0.3])
    rubber.damping(1.0)

    mesh = sphere(20)

    ball = Part()
    ball.open(name='BALL')

    eall = ball.add_elements(mesh.elems, 'S3R', elset='EALL')

    ball.keyword(
        'shell section',
        elset=eall,
        material=rubber,
        data=[(0.1, ), ])

    ball.add_nodes(mesh.coords, nset='NALL')

    ball.keyword('surface', name='SURFACE', type='ELEMENT', data=[(eall, )])

    ball.close()

    ball_1 = Instance()
    ball_1.open(name='BALL-1', part=ball, data=[(0, 0, 0), ])
    ball_1.close()

    ball_2 = Instance()
    ball_2.open(name='BALL-2', part=ball, data=[(6, 0, 0), ])
    ball_2.close()

    assembly = Assembly()
    assembly.open(name='ASSEMBLY')

    assembly += ball_1
    assembly += ball_2

    assembly.close()

    root = Root()

    root += rubber,
    root += ball
    root += assembly

    contact = root.keyword('contact')
    contact.option('contact inclusions', allexterior=None)

    ball_1_nodes, = ball_1['node']

    # Step
    step_1 = Step()
    step_1.open(name='STEP-1', nlgeom='YES')
    step_1.keyword('dynamic', explicit=None, data=[(0., 1., 0., 0.), ])

    # Output request
    output = step_1.keyword('output', field=None, numberinterval=10)
    output.option('node output', data=[('U', 'RF'), ])
    output.option('element output', data=[('LE', 'S'), ])

    # Boundary conditions
    step_1.keyword('boundary', type='VELOCITY', data=[
        [ball_1_nodes, 1, 1, 4.], ])

    step_1.close()

    root += step_1

    # Step
    step_2 = Step()
    step_2.open(name='STEP-2')
    step_2.keyword('dynamic', explicit=None, data=[(0., 1., 0., 0.), ])
    step_2.keyword('boundary', op='NEW')
    step_2.close()

    root += step_2

    with open('test.inp', 'w') as file:
        file.write('%s' % root)


if __name__ == '__main__':

    main()