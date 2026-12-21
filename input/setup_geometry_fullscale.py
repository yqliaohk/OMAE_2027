# ======================================================================
#         DVGeometry Setup
# ====================================================================== 
DVGeo = DVGeometry(FFDFile1)

'''
# Setup curves for ref_axis
x = [0.12/2.0,0.12/2.0]
y = [0.0,-0.3]
z = [0, 0]


tmp = pySpline.Curve(x=x, y=y, z=z, k=2)
X = tmp(numpy.linspace(0, 1, nSpanwise))
c1 = pySpline.Curve(X=X, k=2)
DVGeo.addRefAxis('foil', c1)

'''
# Create reference axis
nRefAxPts = DVGeo.addRefAxis('foil', xFraction=0.25, alignIndex='k')
nSpanwise = nRefAxPts 

def twist(val, geo):
    for i in range(2, nRefAxPts):
        geo.rot_y['foil'].coef[i] = val[i-2]



def taper(val, geo):
    s = geo.extractS('foil')
    s_mid = (s[-1] + s[0])/2
    for i in range(nRefAxPts):
        geo.scale_x['foil'].coef[i] = ((1-0.5*s[i])+(val-1) * (s[i] - s_mid)/(s[0]-s_mid))/(1-0.5*s[i])

def sweep(val, geo):
    C = geo.extractCoef('foil')
    for i in range(1, nRefAxPts):
        C[i,0] = C[i,0] + C[i,1]*val
    geo.restoreCoef(C, 'foil')

if 't' in args.geo:
        DVGeo.addGlobalDV('twist', value=numpy.zeros(nSpanwise-2), func=twist, lower=-5.0, upper=5.0, scale=0.01)
if 'p' in args.geo:
        DVGeo.addGlobalDV('taper', func=taper,value=1.0, lower=0.1, upper=1.5, scale=1)
if 'w' in args.geo:
        DVGeo.addGlobalDV('sweep', func=sweep, value=numpy.tan(0.0/180.0*numpy.pi), lower=numpy.tan(-30.0/180.0*numpy.pi), upper=numpy.tan(30.0/180.0*numpy.pi), scale=0.01)
if 's' in args.geo:
    DVGeo.addLocalDV('shape', lower=-0.5, upper=0.5, axis='z', scale=1.0)
    
DVGeo.FFD.symmPlane = 'z'
indSetA,indSetB = DVGeo.getSymmetricCoefList(pointSelect=None, tol = 1e-8)
if comm.rank == 0:
    print('indSetA',indSetA)
    print('indSetB',indSetB)

# # =====================================================
# #                Setup Design Variable Functions

# def twist(val, geo):
#     # Set all but the root twist values:
#     for i in xrange(1,len(val)+1):
#         geo.rot_z[0].coef[i] = val[i-1]

# def thickness(val, geo):
#     # Set all the thickness scaling factors
#     for i in xrange(len(val)):
#         geo.scale_y[0].coef[i] = val[i]

# def chords(val, geo):

#     s = geo.refAxis.curves[0].s
#     # Interpolate chords:
#     for i in xrange(len(s)):
#         geo.scale[0].coef[i] = (s[i]-s[0])/(s[-1]-s[0])*(val[1]-val[0]) + val[0]

# def span(val, geo):
#     C = geo.extractCoef(0)
#     s = geo.refAxis.curves[0].s

#     for i in xrange(len(C)):
#         C[i,2] = C[i,2] + s[i]*val[0]
#     geo.restoreCoef(C, 0)




#coef = FFD.vols[0].coef.copy()

# First determine the reference chord lengths:                                                                                                                         
#nSec = coef.shape[2]
#sweep_ref = numpy.zeros((nSec,3))

#for k in xrange(nSec):
#    max_x = numpy.max(coef[:,:,k,0])
#    min_x = numpy.min(coef[:,:,k,0])
#    sweep_ref[k,0] = min_x + 0.25*(max_x-min_x)
#    sweep_ref[k,1] = numpy.average(coef[:,:,k,1])
#    sweep_ref[k,2] = numpy.average(coef[:,:,k,2])

#sweep_ref[0,2] = 0.0 # Precise zero at mirror plane
#c0 = pySpline.curve(X=sweep_ref,k=2)
#DVGeo = DVGeometry.DVGeometry([solver_coords], [c0], axis = ['x'],FFD=FFD,
#                               rot_type=5, names = ['solver_coords'])

# # Add the global geometric design variables
# DVGeo.addGlobalDV('span',0, -5, 5, span)
# DVGeo.addGlobalDV('sweep',0,-3, 3, sweep)
# DVGeo.addGlobalDV('chords',numpy.ones(2), .5*numpy.ones(2), 
#                      1.5*numpy.ones(2), chords)
# DVGeo.addGlobalDV('thickness', numpy.ones(nSec), .5*numpy.ones(nSec),
#                      1.5*numpy.ones(nSec), thickness)
# DVGeo.addGlobalDV('twist',numpy.zeros(nSec-1),-10*numpy.ones(nSec-1),
#                      10*numpy.ones(nSec-1), twist)
