
#rst Create DVGeometry object
FFDFile_global = FFDFile0

DVGeo_foil = DVGeometry(FFDFile1, child=True)


#rst Create reference axis

nRefAxPts_foil = DVGeo_foil.addRefAxis('foil', xFraction=0.25, alignIndex='k')

DVGeo = DVGeometry(FFDFile_global)
DVGeo.addChild(DVGeo_foil)
nRefAxPts_global = DVGeo.addRefAxis('global', xFraction=1.0, alignIndex='k')



#rst Dihedral
def dihedral(val, geo):
    C = geo.extractCoef('global')
    for i in range(3, nRefAxPts_global):
        C[i,2] += val[i-1]
    geo.restoreCoef(C, 'global')
#rst Twist
def twist(val, geo):
    for i in range(2, nRefAxPts_foil):
        geo.rot_y['foil'].coef[i] = val[i-2]


# YINGQIAN linear taper
# the upper bound for linear taper = max allowable chord/the current chord
# the lower bound for linear taper = min allowable chord/the current chord

#rst Sweep
def sweep(val, geo):
    C = geo.extractCoef('foil')
    for i in range(1, nRefAxPts_foil):
        C[i,0] = C[i,0] + C[i,1]*val
    geo.restoreCoef(C, 'foil')

def chords(val, geo):
    # Set all the chord values
    for i in range(4, nRefAxPts_global):
        geo.scale['global'].coef[i] = val[i-4]



#rst Add global dvs
nTwist_global = nRefAxPts_global - 1
nTwist_foil = nRefAxPts_foil - 2

# DVGeo.addGlobalDV(dvName='dihedral', value=[0]*nTwist_global, func=dihedral,
#                     lower=-10, upper=10, scale=1)

if 't' in args.geo:
        DVGeo_foil.addGlobalDV(dvName='twist', value=[0]*nTwist_foil, func=twist,
                        lower=-5.0, upper=5.0, scale=0.01)
if 'w' in args.geo:
        DVGeo_foil.addGlobalDV('sweep', func=sweep, value=numpy.tan(0.0/180.0*numpy.pi), 
                    lower=numpy.tan(-30.0/180.0*numpy.pi), upper=numpy.tan(30.0/180.0*numpy.pi), scale=0.1)
if 's' in args.geo:
    DVGeo_foil.addLocalDV('shape', lower=-0.5, upper=0.5, axis='z', scale=1.0)

DVGeo.addGlobalDV('chords', func=chords, value=numpy.ones(nRefAxPts_global-4), lower=0.25, upper=1.5, scale=0.1)

# Don't consider symmetry case for now
# if args.section == 'naca0009':
#     DVGeo.children[0].FFD.symmPlane = 'z'
#     indSetA,indSetB = DVGeo.children[0].getSymmetricCoefList(pointSelect=None, tol = 1e-8)
#     if comm.rank == 0:
#         print('indSetA',indSetA)
#         print('indSetB',indSetB)

