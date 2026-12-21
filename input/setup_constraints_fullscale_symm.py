# ======================================================================
#         DVConstraint Setup
# ====================================================================== 
DVCon = DVConstraints()
DVCon.setDVGeo(DVGeo)

if 's' in args.geo: # arg.shape
    # Only SUmb has the getTriangulatedSurface Function
    DVCon.setSurface(CFDSolver.getTriangulatedMeshSurface())

    # Le/Te constraints
    if 'c' in args.geo:
        DVCon.addLeTeConstraints(0, 'jLow', childIdx=0)
        DVCon.addLeTeConstraints(0, 'jHigh', childIdx=0)
    else:
        DVCon.addLeTeConstraints(0, 'jLow')
        DVCon.addLeTeConstraints(0, 'jHigh')
 
    # Volume constraints
    if args.ratio == 3:
        pt1list = [[0.359, 0.001, 0.0], [0.269, 0.899,0.0]]
        leList = [[0.01, 0.001, 0.0], [0.095, 0.9, 0.0]]
        teList = [[0.35,0.001,0.0],[0.26,0.899,0.0]]

    elif args.ratio == 4:
        pt1list = [[0.479, 0.001, 0.0], [0.359, 1.199,0.0]]
        leList = [[0.01, 0.001, 0.0], [0.125, 1.2, 0.0]]
        teList = [[0.47,0.001,0.0],[0.35,1.199,0.0]]


    #DVCon.addVolumeConstraint(leList, teList, 10, 10, lower=0.5)

    #leList = [[0.02, 0.001, 0.001], [0.02, 0.001, 0.28]]
    #teList = [[0.11, 0.001, 0.001], [0.055,0.001, 0.28]]
    #DVCon.addVolumeConstraint(leList, teList, 10, 10, lower=1.0)

    # Thickness constraints
    if 'L1' in FFDFile1:
        DVCon.addThicknessConstraints2D(leList, teList, nSpan=10, nChord=10, lower=0.5)
        DVCon.addThicknessConstraints1D(pt1list,nCon=10,axis=[0,0,1],lower=1.0)
    elif 'L2' in FFDFile1:
        DVCon.addThicknessConstraints2D(leList, teList, nSpan=6, nChord=6, lower=0.5)
        DVCon.addThicknessConstraints1D(pt1list,nCon=6,axis=[0,0,1],lower=1.0)
    
#    DVCon.addThicknessConstraints1D(pt2list,nCon=20,axis=[0,1,0],lower=1.0)
if 'c' in args.geo:
    DVCon.addMonotonicConstraints('chords',1.0)

DVCon.setSurface(CFDSolver.getTriangulatedMeshSurface())
DVCon.addProjectedAreaConstraint(name='planform',axis='z', lower=1.0, upper=1.0, scale=1.0)
if comm.rank == 0:
    print('symm file')
DVCon.addLinearConstraintsShape(indSetA, indSetB,factorA=1.0, factorB=1.0,lower=0, upper=0, childIdx=0)

if comm.rank == 0:
    fileName = os.path.join(outputDirectory, 'constraints.dat')
    DVCon.writeTecplot(fileName)
    print('Initial projected area: {}'.format(DVCon.constraints['projAreaCon']['planform'].X0))
