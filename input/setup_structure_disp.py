#from numpy import *

# ---------------------------------------------------
# Setup Structural problem
# ---------------------------------------------------
# Material properties

if args.material == 'aluminum':
    rho_6061 = 2700
    E_6061 = 69e9
    ys_6061 = 276e6
    nu = 0.33


    FEASolver = pytacs.pyTACS(bdfFile, comm=comm, options=structOptions)
    FEASolver.addDVGroup('SOLID', include='', nGroup=1)


    def conCallBack(dvNum, compDescripts, userDescript, specialDVs, **kargs):
        con = constitutive.isoSolidStiffness(rho_6061,E_6061,nu,ys_6061)
        scale = [1.0]
        return con, scale

if args.material == 'composite':
    E2=117.8E9  #Pa
    E1=13.4E9  #171.42E3 #  9.08#.
    E3=13.4E9
    G12=3.9E9 #5.29E3 #.
    G23=G12 #.
    nu12=0.25*E1/E2
    nu23=0.25
    nu13=0.45
    rho= 1590 #kg/m^3
    G13 = E1/2.0/(1+nu13)
    Yc=1200E6
    Yt=1970E6
    Zt=Xt= 50E6 #Pa
    Zc=Xc=250E6 #Pa
    ys = 10E7
    S12 = 43E6 #Pa (wasn't given this value, so assumed it)
    S23 = 43E6
    S13 = 25E6
    angle=0.0/180.0*numpy.pi
    maxAngle = -40.0/180*numpy.pi
    minAngle = -40.0/180*numpy.pi


    FEASolver = pytacs.pyTACS(bdfFile, comm=comm, options=structOptions)
    FEASolver.addDVGroup('SOLID', include=[0,1,2], nGroup=1)


    def conCallBack(dvNum, compDescripts, userDescript, specialDVs, **kargs):
        con = constitutive.SolidCompStiffness(rho, E1, E2, E3, nu12,nu13,nu23,G23, G13,G12,Xt, Yt,Zt, Xc,Yc, Zc,S23,S13, S12,angle, dvNum, maxAngle, minAngle)
        # con.setUseHashinStrainCriterion()
        scale = [1.0] # change to 0.01 to have a similar magnitude with sweep
        return con, scale

if args.material == 'composite2':
    E2=80E9  #Pa
    E1=10E9  #171.42E3 #  9.08#.
    E3=10E9
    G12=3.3E9 #5.29E3 #.
    G23=G12 #.
    nu12=0.32*E1/E2
    nu23=0.32
    nu13=0.32
    rho= 2150 #kg/m^3
    G13 = E1/2.0/(1+nu13)
    Yc=1480E6
    Yt=1950E6
    Zt=Xt= 50E6 #Pa
    Zc=Xc=200E6 #Pa
    ys = 10E7
    S12 = 43E6 #Pa (wasn't given this value, so assumed it)
    S23 = 43E6
    S13 = 25E6
    angle=0.0/180.0*numpy.pi
    maxAngle = 5.0/180*numpy.pi
    minAngle = -40.0/180*numpy.pi


    FEASolver = pytacs.pyTACS(bdfFile, comm=comm, options=structOptions)
    FEASolver.addDVGroup('SOLID', include='', nGroup=1)


    def conCallBack(dvNum, compDescripts, userDescript, specialDVs, **kargs):
        con = constitutive.SolidCompStiffness(rho, E1, E2, E3, nu12,nu13,nu23,G23, G13,G12,Xt, Yt,Zt, Xc,Yc, Zc,S23,S13, S12,angle, dvNum, maxAngle, minAngle)
        # con.setUseHashinStrainCriterion()
        scale = [1.0] # change to 0.01 to have a similar magnitude with sweep
        return con, scale

        
FEASolver.createTACSAssembler(conCallBack)

# --------------- Add Functions -------------------------
# Mass Functions
FEASolver.addFunction('mass', functions.StructuralMass)
# FEASolver.addFunction('solid', functions.StructuralMass, include='SOLID')

# KS Functions
if 'partitioned' in bdfFile:
    if args.section == 'naca0009':
        ks0 = FEASolver.addFunction('ks0', functions.AverageKSFailure, include=[2], KSWeight=KSWeight1, safetyFactor=loadFactor)
        tip_u = FEASolver.addFunction('tip_u', functions.AggregateDisplacement, include=[0], KSWeight=KSWeight2, axisIndex=2)
    elif args.section == 'e1127':
        ks0 = FEASolver.addFunction('ks0', functions.AverageKSFailure, include=[0], KSWeight=KSWeight1, safetyFactor=loadFactor)
        tip_u = FEASolver.addFunction('tip_u', functions.AggregateDisplacement, include=[2], KSWeight=KSWeight2, axisIndex=2)
else:
    ks0 = FEASolver.addFunction('ks0', functions.AverageKSFailure, KSWeight=KSWeight1, safetyFactor=loadFactor)
    tip_u = FEASolver.addFunction('tip_u', functions.AggregateDisplacement, KSWeight=KSWeight2, axisIndex=2)
FEASolver.functionList['tip_u'].setAggregateType(4)
FEASolver.functionList['tip_u'].setQuadratureType(0)
# FEASolver.addFunction('max0',functions.MaxFailure, include=ks0, loadFactor=loadFactor)

