# ======================================================================
#         Import modules
# ======================================================================
import os
import argparse
import numpy
import sys
import datetime
from mpi4py import MPI
from baseclasses import *
from tacs_orig import *
from adflow import ADFLOW
from idwarp import *
from pygeo import *
from pyspline import *
from multipoint import *
from pyaerostructure import *
from sqlitedict import SqliteDict
#from repostate import *
from pyoptsparse import Optimization, OPT
# ======================================================================
#         Input Information
# ======================================================================
# Use Python's built-in Argument parser to get commandline options
parser = argparse.ArgumentParser()
parser.add_argument("--output", help='Output directory', type=str, default='./')
parser.add_argument("--ratio", help='length ratio', type=int, default=3)
parser.add_argument("--section", help='which section to use: naca0009 or e1127', type=str, default='naca0009')
parser.add_argument("--nstruct", help='structural procs number', type=int, default=4)
parser.add_argument("--case", help='symm or asymm', type=str, default='asymm') 
parser.add_argument("--nGroup", help='number of groups', type=int, default=None)
parser.add_argument("--grid", help='grid level', type=int, default=3)
parser.add_argument("--ffd", help='ffd level', type=int, default=2)
parser.add_argument("--input", help='Input directory', type=str, default='./')
parser.add_argument("--material", help='composite, aluminum, stainless steel, multi_carbon, multi_mixed', type=str, default='aluminum')   
parser.add_argument("--solver", help='MD solver', type=str, default='GS')
parser.add_argument("--condition", help='condition number', type=int, default=1)                
parser.add_argument("--geo", help='s(for shape), t(for twist), c(for chord), w(for sweep)', type=str, default='st')
parser.add_argument("--oldhist", help='old optimizatio history', type=str, default=None)
parser.add_argument('--hotstart', type=str, default=None)
parser.add_argument("--niter", help='The evaluation step from old hist', type=int, default=-1)
parser.add_argument("--optimizer", help="optimizer to use", type=str, default='snopt')
parser.add_argument("--dispratio", help="displacement ratio = tip chord/target disp", type=int, default=2)
parser.add_argument("--KSweight1", help='KSweight for failure', type=float, default=100.0)
parser.add_argument("--KSweight2", help='KSweight for disp', type=float, default=500.0)
parser.add_argument("--loadFactor", help='loadfactor', type=float, default=3.0)
parser.add_argument("--runmode", help="script run mode, opt or analysis", type=str, default='opt')
parser.add_argument('--optOptions', type=str, help="Options for the optimizer.", default="{}")# Specify options \
#like this: --optOptions="{'name':value}"", default="{}"')
# parser.parse_args() must be called
args = parser.parse_args()
# This "executes" the optimization options to get a dictionary
# exec('optOptions=%s'% args.optOptions)

outputDirectory = args.output
inputDir = args.input
nIteration = args.niter

if args.runmode == 'analysis': 
    outputDirectory = outputDirectory + '_analysis_'+ '%d'%nIteration



execfile('external_multi.py')

# create output dir if its not there
if MPI.COMM_WORLD.rank == 0:
    if not os.path.exists(outputDirectory):
        os.makedirs(outputDirectory)
        
month = datetime.datetime.now().month
day = datetime.datetime.now().day

if args.nGroup is not None:
    nGroup = args.nGroup
else:
    nGroup=nCruiseCases

nProcPerGroup = MPI.COMM_WORLD.size/nGroup

loadFactor = args.loadFactor
KSWeight1 = args.KSweight1
KSWeight2 = args.KSweight2

npStruct = args.nstruct
npAero = nProcPerGroup - npStruct
cruiseProblems = []
CRUISE_CL_STAR = {}
cavitation_ratio = {}                                                                                                                                          
CRUISE_weight = {}

# Set all the Solver options here:
structOptions = {
    'transferSize':100000000000.0,
    'transferGaussOrder':3,
    'varsPerNode':3,
    'writeDesignVariables':True}
mdOptions = {
    # Tolerances
    'relTol':1e-7,
    # 'printtiming': True,
    'adjointRelTol':1e-7,
    
    # Output Options
    'outputDir':outputDirectory,
    'saveIterations':True,
    # 'writeiterationsolutions':True,
      
    # Solution Options
    'damp0':0.8,
    'dampLB':0.4,
    'dampUB':1.2,
    # 'dispScale':0.8,
    'nMDIter':100,
    'MDSolver':args.solver,
    'nGSStartup':10,
    'MDSubSpaceSize':30,

    # Adjoint optoins
    'adjointSolver':'KSP',
    'adjointsubspacesize':100,
    'nadjointiter':300,  
    'adjointpc':'GS', 
    # Monitor Options
    'monitorVars':['cl', 'cd', 'lift', 'norm_u', 'damp'],
    }


AEROSOLVER = ADFLOW

gridFile = ransFile
CFL=1.5
MGCYCLE = 'sg'
MGSTART = -1
nCycles = 1500#2000#80000
vis4 = 0.0156
vis2 = 0.0
    
aeroOptions = {
    # Common Parameters
    'gridFile':gridFile,
    'outputDirectory':outputDirectory,
    'printTiming':False,
    'printIterations':False,

    # Physics Parameters
    'equationType':'rans',

    # Common Parameters
    'CFL':CFL,
    'CFLCoarse':CFL,
    #'discretization':'central plus matrix dissipation',
    #'coarsediscretization':'central plus matrix dissipation',
    'MGCycle':MGCYCLE,
    'MGStartLevel':MGSTART,
    'nCyclesCoarse':1500,#2000,#5000,
    'nCycles':nCycles,
    'nsubiterturb':7,#3,
    'useNKSolver':True,
    'NKSwitchTol':1e-6,
    'liftindex':3,
    #'miniterationnum':50,
    'vis2':vis2,
    'vis4':vis4,
    #'lowspeedpreconditioner':True,
    #'frozenTurbulence':False,
    'monitorvariables': ['resrho','cl','cd','cavitation','yplus'],
    'surfaceVariables':['cp','vx','vy','vz','mach','cf'],
    # 'smoother':'dadi',
    #'turbresscale':10000000.0,
    'nkjacobianlag':5,
    'nksubspacesize':500,
    'nkasmoverlap':2,
    'nkouterpreconits':3,
    'nkpcilufill':2,
    'nkadpc':True,

    # Convergence Parameters
    'L2Convergence':1e-10,
    'L2ConvergenceCoarse':1e-2,
    'L2ConvergenceRel':1e-3,
    #'useNKSolver':useNK,

    # Adjoint Parameters
    'adjointL2Convergence':1e-7,
    'adjointSolver':'gmres',
    'approxPC':True,
    'ADPC':True,
    'adjointMaxIter': 5000,
    'adjointSubspaceSize':250, 
    'ILUFill':2,
    'ASMOverlap':2,
    'outerPreconIts':3,
    'innerPreconIts':3,

    'useANKSolver':True,
    'nsubiterturb':10,
    'anksecondordswitchtol':1e-3,
    'ankswitchTol':0.1,
    'ankpcilufill':2,
    'ankasmoverlap':2,
    'ankmaxiter':40,
    #'ANKstepfactor':0.5,
    #'ankjacobianlag':3,
    #'ankswitchtol':1E0,
    'rkreset':True, # not set before, default is false
    # 'nrkreset':20, # number of RK iterations for resetting, default is 5
    'infchangecorrection':True, # default is False

    # cavitation flag
    'computecavitation': True,
    'cavitationnumber':0.35,
    'cavsensorsharpness': 15.0,
    'cavsensoroffset': 0.2,
    }

meshOptions = {
    'gridFile':gridFile,
    'errTol':0.00001,
    'aExp': 3.0,
    'bExp': 5.0,
    'LdefFact':100.0,
    'alpha':0.25,
    }

optOptions = {'Major feasibility tolerance':1.0e-5,
            'Major optimality tolerance':1.0e-5, 
            'Verify level':0, 
            'Major iterations limit':300, #400,
            'Minor iterations limit':1000000,
            'Hessian updates':15,
            'New superbasics limit': 500,
            'Major step limit':0.01,#.01,
            'Nonderivative linesearch':None,
            'Function precision':1.0e-6,
            'Print file': '{}/SNOPT_print_{}{}.out'.format(outputDirectory, month, day),
            'Summary file': '{}/SNOPT_summary_{}{}.out'.format(outputDirectory, month, day),
            'Problem Type':'Minimize',
            'Difference interval':1E-5, # step to check difference
            }


#  Create multipoint communication object
MP = multiPointSparse(MPI.COMM_WORLD)
MP.addProcessorSet('cruise', nMembers=nGroup, memberSizes=nProcPerGroup)
gcomm, setComm, setFlags, groupFlags, ptID = MP.createCommunicators()
setName = MP.getSetName()
ptDirs = MP.createDirectories(args.output)

# Create aero/structural comms from the 'gcomm' returned from the MP
# object. The 'flags' is used to determine which processor we are
# on. flags[aeroID] will be true on a aero proc, and flags[structID]
# will be true on a structure process. 
comm, flags = createGroups([npAero, npStruct], comm=gcomm)
structID = 1
aeroID = 0


# Create a directory for all standard output
stdoutDir = os.path.join(args.output, 'stdout')
if MP.gcomm.rank == 0:
    os.system('mkdir -p %s'%stdoutDir)
MP.gcomm.barrier()

if MPI.COMM_WORLD.rank == 0:
    # Echo the args:
    print ('Arguments are:')
    for arg in vars(args):
        print (arg,':', getattr(args, arg))
    print ('Environment is:')
    print (os.getenv("CONDA_DEFAULT_ENV"))

#Redirect STDOUT of the roots of the gcomm to a file. Everything else
#we can just let dump into the output file:
if args.nGroup is None:
    if gcomm.rank == 0:
        fName = os.path.join(stdoutDir, '%s_%d.out'%(setName, ptID))
        outFile = open(fName, 'w')
        redirectIO(outFile)
    aeroOptions['outputDirectory'] = ptDirs[setName][ptID]
    mdOptions['outputDir'] = ptDirs[setName][ptID]

# Setup Geometry
if 'c' in args.geo: # chord in dvs
    execfile(inputDir+'setup_geometry_fullscale_chord.py')
else:
    execfile(inputDir+'setup_geometry_fullscale.py')

# Create discipline solvers
if flags[aeroID]:
    CFDSolver = AEROSOLVER(options=aeroOptions, comm=comm)
    CFDSolver.setDVGeo(DVGeo)  
    mesh = USMesh(options=meshOptions, comm=comm)
    CFDSolver.setMesh(mesh)
    FEASolver = None
    CFDSolver.addLiftDistribution(150,'y')
    if args.section == 'e1127':
        CFDSolver.addFamilyGroup('cav_surf',['LE','upp','low','tip'])
    elif args.section == 'naca0009':
        CFDSolver.addFamilyGroup('cav_surf',['LE', 'upp_LE','low_LE','upp','low','tip'])
    CFDSolver.addFunction('cavitation', 'cav_surf', 'target_cavitation')

    if args.ratio == 3:
        CFDSolver.addSlices('y',numpy.linspace(0.09,0.9,10))
    elif args.ratio == 4:
        CFDSolver.addSlices('y',numpy.linspace(0.12,1.2,10))


elif flags[structID]:
    execfile(inputDir+'setup_structure_disp.py')
    FEASolver.setDVGeo(DVGeo)
    CFDSolver = None

# Setup Constraints
if flags[aeroID]:
    if args.case == "asymm":
        execfile(inputDir+'setup_constraints_fullscale.py')
    elif args.case == 'symm':
        execfile(inputDir+'setup_constraints_fullscale_symm.py')

for j in xrange(nCruiseCases):
    ap = AeroProblem(name='cruise%d'%j, alpha=alpha[j], # 12.0
                    areaRef=reference_area, chordRef=reference_chord, T=288.15,
                    V=V[j], rho=1025,
                    xRef=reference_x, yRef=0.0, zRef=0.0, # gamma = 1.0, no gamma_setting before, the default is 1.4

                    evalFuncs=['cl','cd','cavitation','target_cavitation'],
                    # evalFuncs=['cavitation','cd'],

                    R=461.9,  SSuthDim=243.372, muSuthDim=1.08e-3, TSuthDim=288.15)
    ap.addDV('alpha', lower=-5, upper=10.0, scale=0.1)       

    if 'multi' in args.material:
        sp = StructProblem(ap.name, evalFuncs=['mass','ks0','ks1','tip_u'])          
    else:                                                                                                                                                      
        sp = StructProblem(ap.name, evalFuncs=['mass','ks0','tip_u'])
    asp = AeroStructProblem(ap, sp)
    cruiseProblems.append(asp)
    CRUISE_CL_STAR[ap.name] = CL_stars[j]
    CRUISE_weight[ap.name] = Weight[j]
    cavitation_ratio[ap.name] = cavitationAreaRatio[j]

# Create the final aerostructural solver
transferOptions = {}

# Create transfer object
transfer = TACSLDTransfer(CFDSolver, FEASolver, gcomm, options=transferOptions)

# Create the final aerostructural solver
AS = AeroStruct(CFDSolver, FEASolver, transfer, gcomm, options=mdOptions)



def cruiseObj(x):
    funcs = {}
    DVGeo.setDesignVars(x)
    if flags[aeroID]:
        DVCon.evalFunctions(funcs)
    if flags[structID]:
        FEASolver.setDesignVars(x)
        FEASolver.evalConstraints(funcs)
    for i in range(nCruiseCases):
        if args.nGroup is not None:
            cruiseProblems[i].setDesignVars(x)
            if flags[aeroID]:
                CFDSolver.adflow.inputphysics.cavitationnumber = cavitationnumber[i]
            if gcomm.rank == 0:
                print 'My Velocity is:',cruiseProblems[i].AP.V
                if flags[aeroID]:
                    print 'My cavitation number is:', CFDSolver.adflow.inputphysics.cavitationnumber
                print 'My alpha is:', cruiseProblems[i].AP.alpha
            AS(cruiseProblems[i])
            AS.evalFunctions(cruiseProblems[i], funcs, ['cl','cd','target_cavitation','ks0','tip_u'])
            AS.checkSolutionFailure(cruiseProblems[i], funcs)
        else:
            if i%nGroup == ptID:
                cruiseProblems[i].setDesignVars(x)
                if flags[aeroID]:
                    CFDSolver.adflow.inputphysics.cavitationnumber = cavitationnumber[i]
                if gcomm.rank == 0:
                    print 'My Velocity is:',cruiseProblems[i].AP.V
                    if flags[aeroID]:
                        print 'My cavitation number is:', CFDSolver.adflow.inputphysics.cavitationnumber
                    print 'My alpha is:', cruiseProblems[i].AP.alpha
                AS(cruiseProblems[i])
                AS.evalFunctions(cruiseProblems[i], funcs, ['cl','cd','target_cavitation','ks0','tip_u'])
                AS.checkSolutionFailure(cruiseProblems[i], funcs)
    if gcomm.rank == 0:
        print x, funcs
    return funcs

def cruiseSens(x, funcs):
    funcsSens = {}
    for i in range(nCruiseCases):
        if args.nGroup is not None:
            if flags[aeroID]:
                CFDSolver.adflow.inputphysics.cavitationnumber = cavitationnumber[i]
            AS.evalFunctionsSens(cruiseProblems[i], funcsSens, ['cl','cd','target_cavitation','ks0','tip_u'])
        else:
            if i%nGroup == ptID:
                if flags[aeroID]:
                    CFDSolver.adflow.inputphysics.cavitationnumber = cavitationnumber[i]
                AS.evalFunctionsSens(cruiseProblems[i], funcsSens, ['cl','cd','target_cavitation','ks0','tip_u'])
    if flags[aeroID]:
        DVCon.evalFunctionsSens(funcsSens)
    if gcomm.rank == 0:
        print x, funcsSens
    return funcsSens



def objCon(funcs, printOK, passThrough):
    # Assemble the uniformly weighted objective
    funcs['obj'] = 0.0
    # if args.case == 'symm':
    #     funcs['obj'] = (funcs[cruiseProblems[1].name+'_cd'] )*CRUISE_weight[cruiseProblems[1].name] + (funcs[cruiseProblems[0].name+'_target_cavitation']/cruiseProblems[0].AP.areaRef)*CRUISE_weight[cruiseProblems[0].name] + (funcs[cruiseProblems[2].name+'_target_cavitation']/cruiseProblems[2].AP.areaRef)*CRUISE_weight[cruiseProblems[2].name]
    for asp in cruiseProblems:
        if MPI.COMM_WORLD.rank == 0:
            print asp.name
        # if args.case == 'asymm':
        funcs['obj'] += (funcs[asp.name+'_cd'] )*CRUISE_weight[asp.name]
        funcs['cl_con_'+asp.name] = funcs[asp.name+'_cl'] - CRUISE_CL_STAR[asp.name]
        funcs['cavitation_con_'+asp.name] = (funcs[asp.name+'_target_cavitation']/2/asp.AP.areaRef)/cavitation_ratio[asp.name]
    if args.case == 'asymm':
        funcs['ks0_con_'+cruiseProblems[-1].name] = funcs[cruiseProblems[-1].name+'_ks0']
        funcs['disp_con_'+cruiseProblems[-1].name] = funcs[cruiseProblems[-1].name+'_tip_u']/(asp.AP.chordRef*2.0/3.0/args.dispratio)
    elif args.case == 'symm':
        funcs['ks0_con_'+cruiseProblems[1].name] = funcs[cruiseProblems[1].name+'_ks0']
        funcs['disp_con_'+cruiseProblems[1].name] = funcs[cruiseProblems[1].name+'_tip_u']/(asp.AP.chordRef*2.0/3.0/args.dispratio)
    if 'multi' in args.material:
        funcs['ks1_con_'+cruiseProblems[-1].name] = funcs[cruiseProblems[-1].name+'_ks1']
            # funcs['ks2_con_'+asp.name] = funcs[asp['ks2']]
            # funcs['ks3_con_'+asp.name] = funcs[asp['ks3']]
    if printOK:
        print('funcs are\n')
        print funcs
    return funcs

# Setup Optimization Problem
optProb = Optimization('Basic Aero-Structural Optimization', MP.obj)

# ---------- Design Variables/Constraints ------------
DVGeo.addVariablesPyOpt(optProb)

if (args.material == 'composite') or ('multi' in args.material):
    if flags[structID]:
        FEASolver.addVariablesPyOpt(optProb)

for asp in cruiseProblems:
    asp.addVariablesPyOpt(optProb)
    optProb.addCon('cl_con_'+asp.name, lower=0.0, upper=0.0,scale=1.0)
    optProb.addCon('cavitation_con_'+asp.name, upper=1.0, scale=1.0)

if flags[aeroID]:
    DVCon.addConstraintsPyOpt(optProb)
if flags[structID]:
    FEASolver.addConstraintsPyOpt(optProb)

optProb.addCon('disp_con_'+cruiseProblems[-1].name, upper=1.0)
optProb.addCon('ks0_con_'+cruiseProblems[-1].name, upper=1.0)
if 'multi' in args.material:
    optProb.addCon('ks1_con_'+cruiseProblems[-1].name, upper=1.0)
    # optProb.addCon('ks2_con_'+cruiseProblems[-1].name, upper=1.0)
    # optProb.addCon('ks3_con_'+cruiseProblems[-1].name, upper=1.0)
                
# Objective:
optProb.addObj('obj',scale=50.0)

# The MP object needs the 'obj' and 'sens' function for each proc set,
# the optimization problem and what the objcon function is:
MP.addProcSetObjFunc('cruise', cruiseObj)
MP.addProcSetSensFunc('cruise',cruiseSens)
MP.setObjCon(objCon)
MP.setOptProb(optProb)

# Create optimizer
opt = OPT(args.optimizer, options=optOptions)

# Load the optimized structural variables
#optProb.setDVsFromHistory('struct.hst')

# Print Optimization Problem and sparsity
if MPI.COMM_WORLD.rank == 0:
    print optProb
optProb.printSparsity()
histFile = os.path.join(outputDirectory, 'opt_hist')
    
print(args.oldhist)
key = None
if args.oldhist is not None:
    if (args.niter > -1) :
        db = SqliteDict(args.oldhist)
        nkey = int(db['last']) + 1
        iteration = -1
        for i in range(nkey):
            key = '%d' % i
            if any('funcs' == s for s in db[key].keys()):
                iteration += 1
            if iteration == nIteration:
                xhist = db[key]['xuser']
                break
    else:
        # print('loading old hist \n')
        db = SqliteDict(args.oldhist)
        # print('done loading db')
        # if comm.rank == 0:
        #     print('db 0 :\n')
        #     print(db['0'])
        xhist = db[db['last']]['xuser']
        if comm.rank == 0:
            print('xhist :\n')
            print(xhist)

if args.runmode == 'opt':
    if args.oldhist is not None:
        if key is not None:
            optProb.setDVsFromHistory(args.oldhist,key=key)
        else:
            # if MP.gcomm.rank == 0:
            #     print('setting hist \n')
            optProb.setDVsFromHistory(args.oldhist)
            if MP.gcomm.rank == 0:
                print('Done setting hist\n')
        # sol = opt(optProb, MP.sens,storeHistory=histFile)
    if args.hotstart is not None:
        sol = opt(optProb, MP.sens,hotStart=args.hotstart,storeHistory=histFile)
    else:
        sol = opt(optProb, MP.sens,storeHistory=histFile)
    if MPI.COMM_WORLD.rank == 0:
        print sol
        
elif args.runmode == 'analysis':
    funcs, fail = MP.obj(xhist)
    if MPI.COMM_WORLD.rank == 0:
        print funcs, fail




