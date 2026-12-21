# ==============================================================================
#       Initialize TACS
# ==============================================================================

FEASolver = pytacs.pyTACS(bdfFile, comm=comm, options=structOptions)
# ==============================================================================
#       Set up design variable groups
# ==============================================================================
# Give each top layer it own design variable gruop under the 'TOP' category
# FEASolver.addDVGroup('second', include=[1,5,9,13,17,21])
# FEASolver.addDVGroup('third', include=[2,6,10,14,18,22])
# FEASolver.addDVGroup('four', include=[3,7,11,15,19,23])
# FEASolver.addDVGroup('top', include=[0,4,8,12,16,20])

# Used for multi_20064
if "20064" in bdfFile:
    FEASolver.addDVGroup('inner', include=[1,5,9,13,17,21,2,6,10,14,18,22])
    FEASolver.addDVGroup('outer', include=[3,7,11,15,19,23,0,4,8,12,16,20])

# Used for multi_21120
if "21120" in bdfFile:
    FEASolver.addDVGroup('inner', include=[1,5,9,13,17,21,25,29,33,2,6,10,14,18,22,26,30,34])
    FEASolver.addDVGroup('outer', include=[0,4,8,12,16,20,24,28,32,3,7,11,15,19,23,27,31,35])

if "168960" in bdfFile:
    FEASolver.addDVGroup('inner', include=[1,5,9,13,17,21,25,29,33,2,6,10,14,18,22,26,30,34])
    FEASolver.addDVGroup('outer', include=[0,4,8,12,16,20,24,28,32,3,7,11,15,19,23,27,31,35])

if args.material == 'multi_carbon':
    def conCallBack(dvNum, compDescripts, userDecripts, specialDVs, **kwags):

        cd = userDecripts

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
        maxAngle = 40.0/180*numpy.pi
        minAngle = -40.0/180*numpy.pi

        con = constitutive.SolidCompStiffness(rho, E1, E2, E3, nu12,nu13,nu23,G23, G13,G12,Xt, Yt,Zt, Xc,Yc, Zc,S23,S13, S12,angle, dvNum, maxAngle, minAngle)
        if args.criteria == "cuntze":
            con.setUseConservativeCriterion()
        elif args.criteria == "hashin":
            con.setUseHashinCriterion()
        dvNum+=1
        scale = [1.0]
        return con, scale


if args.material == 'multi_mixed':
    def conCallBack(dvNum, compDescripts, userDecripts, specialDVs, **kwags):
        print(userDecripts)
        print('/n')

        cd = userDecripts

        if ('top' in cd) or ('four' in cd):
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
            maxAngle = 40.0/180*numpy.pi
            minAngle = -40.0/180*numpy.pi

        elif ('second' in cd) or ('third' in cd):
            # glass mat properties
            E2=6.8E9  #Pa
            E1=5.0E9  #171.42E3 #  9.08#.
            E3=5.0E9
            G12=2.5E9 #5.29E3 #.
            G23=G12 #.
            nu12=0.30*E1/E2
            nu23=0.30
            nu13=0.30
            rho= 1370 #kg/m^3
            G13 = E1/2.0/(1+nu13)
            Yc=138E6
            Yt=138E6
            Zt=Xt= 96E6 #Pa
            Zc=Xc=96E6 #Pa
            ys = 10E7
            S12 = 43E6 #Pa (wasn't given this value, so assumed it)
            S23 = 43E6
            S13 = 43E6
            angle=0.0/180.0*numpy.pi
            maxAngle = 40.0/180*numpy.pi
            minAngle = -40.0/180*numpy.pi


        con = constitutive.SolidCompStiffness(rho, E1, E2, E3, nu12,nu13,nu23,G23, G13,G12,Xt, Yt,Zt, Xc,Yc, Zc,S23,S13, S12,angle, dvNum, maxAngle, minAngle)
        if args.criteria == "cuntze":
            con.setUseConservativeCriterion()
        elif args.criteria == "hashin":
            con.setUseHashinCriterion()
        dvNum+=1
        scale = [1.0]
        return con, scale


FEASolver.createTACSAssembler(conCallBack)


# --------------- Add Functions -------------------------
# Mass function
FEASolver.addFunction('mass', functions.StructuralMass)

# KS functions
# ks0 = FEASolver.addFunction('ks0', functions.AverageKSFailure, include=[0,4,8,12,16,20], KSWeight=KSWeight, loadFactor=loadFactor)
# ks1 = FEASolver.addFunction('ks1', functions.AverageKSFailure, include=[1,5,9,13,17,21], KSWeight=KSWeight, loadFactor=loadFactor)
# ks2 = FEASolver.addFunction('ks2', functions.AverageKSFailure, include=[2,6,10,14,18,22], KSWeight=KSWeight, loadFactor=loadFactor)
# ks3 = FEASolver.addFunction('ks3', functions.AverageKSFailure, include=[3,7,11,15,19,23], KSWeight=KSWeight, loadFactor=loadFactor)

if 'partitioned' in bdfFile:
    if args.section == 'naca0009':
        ks0 = FEASolver.addFunction('ks0', functions.AverageKSFailure, include=[12,13,14,15,16,17,18,19,20,21,22,23], KSWeight=KSWeight1, loadFactor=loadFactor)
        tip_u = FEASolver.addFunction('tip_u', functions.AggregateDisplacement, include=[0,1,2,3,4,5,6,7,8,9,10,11], KSWeight=KSWeight2, axisIndex=2)
    elif args.section == 'e1127':
        raise Exception('Mesh for E127 multilayer not available yet')
else:
    ks0 = FEASolver.addFunction('ks0', functions.AverageKSFailure, KSWeight=KSWeight1, loadFactor=loadFactor)
    tip_u = FEASolver.addFunction('tip_u', functions.AggregateDisplacement, KSWeight=KSWeight2, axisIndex=2)
FEASolver.functionList['tip_u'].setAggregateType(4)
FEASolver.functionList['tip_u'].setQuadratureType(0)
# ks1 = FEASolver.addFunction('ks1', functions.AverageKSFailure, include=[1,5,9,13,17,21,2,6,10,14,18,22], KSWeight=KSWeight, loadFactor=loadFactor)