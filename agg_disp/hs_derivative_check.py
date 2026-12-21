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
import copy
#from repostate import *
from pyoptsparse import Optimization, OPT
# ======================================================================
#         Input Information
# ======================================================================
# Use Python's built-in Argument parser to get commandline options
parser = argparse.ArgumentParser()
parser.add_argument("--output", help='Output directory', type=str, default='./')
parser.add_argument("--ratio", help='length ratio', type=int, default=3)
parser.add_argument("--nstruct", help='structural procs number', type=int, default=4)
parser.add_argument("--input", help='Input directory', type=str, default='./')
parser.add_argument("--material", help='composite, aluminum, stainless steel, multi_carbon, multi_mixed', type=str, default='aluminum')   
parser.add_argument("--solver", help='MD solver', type=str, default='GS')
parser.add_argument("--condition", help='condition number', type=int, default=1)                
parser.add_argument("--geo", help='s(for shape), t(for twist), c(for chord), w(for sweep)', type=str, default='st')
parser.add_argument("--oldhist", help='old optimizatio history', type=str, default=None)
parser.add_argument("--hotstart", help='optimization mode: 1) new;2) coldstart; 3)hotstart', type=bool, default=False)
parser.add_argument("--niter", help='The evaluation step from old hist', type=int, default=-1)
parser.add_argument("--optimizer", help="optimizer to use", type=str, default='snopt')
parser.add_argument('--optOptions', type=str, help="Options for the optimizer.", default="{}")# Specify options \
#like this: --optOptions="{'name':value}"", default="{}"')
# parser.parse_args() must be called
args = parser.parse_args()
# This "executes" the optimization options to get a dictionary
# exec('optOptions=%s'% args.optOptions)

outputDirectory = args.output
inputDir = args.input
nIteration = args.niter
KSWeight1= 100
KSWeight2= 100

if MPI.COMM_WORLD.rank == 0:
    # Echo the args:
    print ('Arguments are:')
    for arg in vars(args):
        print (arg,':', getattr(args, arg))

if args.ratio == 3:
    execfile('external_ratio3.py')
elif args.ratio == 4:
    execfile('external_ratio4.py')
    
j =  args.condition

# create output dir if its not there
if MPI.COMM_WORLD.rank == 0:
    if not os.path.exists(outputDirectory):
        os.makedirs(outputDirectory)
        
month = datetime.datetime.now().month
day = datetime.datetime.now().day


nTwist = 3
nGroup=1
nProcPerGroup = MPI.COMM_WORLD.size/nGroup

loadFactor = 3.0
KSWeight = 80.0
BETA = 2.0

npStruct = args.nstruct
npAero = nProcPerGroup - npStruct
cruiseProblems = []
CRUISE_CL_STAR = {}
cavitationArea = {}
nCruiseCases = 1                                                                                                                                          


# Set all the Solver options here:
structOptions = {
    'transferSize':100000000000.0,
    'transferGaussOrder':3,
    'varsPerNode':3,
    'writeDesignVariables':True,
    # 'KSMSolver':'GMRES', 
    # 'orderingType':'AMD',
    # 'transferFileName':'transfer',
    # 'outputdir':outputDirectory,
    'subSpaceSize':10}
mdOptions = {
    # Tolerances
    'relTol':1e-7,
    'printtiming': True,
    'adjointRelTol':1e-8,
    
    # Output Options
    'outputDir':outputDirectory,
    'saveIterations':True,
    # 'writeiterationsolutions':True,
      
    # Solution Options
    'damp0':0.8,
    'dampLB':0.5,
    'dampUB':1.2,
    # 'dispScale':0.8,
    'nMDIter':100,
    'MDSolver':args.solver,
    'nGSStartup':20,
    'MDSubSpaceSize':100,
    'nktype':'newtonls',
    'monitorasksp':True,
    'ASKSPrelTol':1e-8,
    'coldstartmda':True,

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
    'printTiming':True,
    'printIterations':True,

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
    # 'rkreset':True, # not set before, default is false
    # 'nrkreset':20, # number of RK iterations for resetting, default is 5
    'infchangecorrection':True, # default is False

    # cavitation flag
    'computecavitation': True,
    'cavitationnumber':cavitationnumber[j],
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
            'Difference interval':1E-4, # step to check difference
            }


#  Create multipoint communication object
MP = multiPointSparse(MPI.COMM_WORLD)
MP.addProcessorSet('combined', nMembers=nGroup, memberSizes=nProcPerGroup)
gcomm, setComm, setFlags, groupFlags, ptID = MP.createCommunicators()

# Create aero/structural comms from the 'gcomm' returned from the MP
# object. The 'flags' is used to determine which processor we are
# on. flags[aeroID] will be true on a aero proc, and flags[structID]
# will be true on a structure process. 
comm, flags = createGroups([npStruct, npAero], comm=gcomm)
aeroID = 1
structID = 0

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
    if args.ratio == 3:
        CFDSolver.addSlices('y',numpy.linspace(0.09,0.9,10))
    elif args.ratio == 4:
        CFDSolver.addSlices('y',numpy.linspace(0.12,1.2,10))


elif flags[structID]:
    if 'multi' in args.material:
        execfile(inputDir+'setup_multilayer.py')
    else:
        execfile(inputDir+'setup_structure_disp.py')
    FEASolver.setDVGeo(DVGeo)
    CFDSolver = None

# Setup Constraints
# if flags[aeroID]:
#     execfile(inputDir+'setup_constraints_fullscale.py')

ap = AeroProblem(name='cruise_V=%d'%V[j], alpha=alpha[j], # 12.0
                areaRef=reference_area, chordRef=reference_chord, T=288.15,
                V=V[j], rho=1025,
                xRef=reference_x, yRef=0.0, zRef=0.0, # gamma = 1.0, no gamma_setting before, the default is 1.4

                evalFuncs=['cl','cd'],
                # evalFuncs=['cavitation','cd'],

                R=461.9,  SSuthDim=243.372, muSuthDim=1.08e-3, TSuthDim=288.15)
ap.addDV('alpha', lower=-5, upper=10.0, scale=0.1)       

if 'multi' in args.material:
    sp = StructProblem(ap.name, evalFuncs=['mass','ks0','ks1','tip_u'])          
else:                                                                                                                                                        
    sp = StructProblem(ap.name, evalFuncs=['ks0','tip_u'])
asp = AeroStructProblem(ap, sp)


# Create the final aerostructural solver
transferOptions = {}

# Create transfer object
transfer = TACSLDTransfer(CFDSolver, FEASolver, gcomm, options=transferOptions)

# Create the final aerostructural solver
AS = AeroStruct(CFDSolver, FEASolver, transfer, gcomm, options=mdOptions)

# old transfer
# AS = AeroStruct(CFDSolver, FEASolver, gcomm, options=mdOptions)





# ---------- Design Variables/Constraints ------------
# DVGeo.addVariablesPyOpt(optProb)

# if (args.material == 'composite') or ('multi' in args.material):
#     if flags[structID]:
#         FEASolver.addVariablesPyOpt(optProb)


# asp.addVariablesPyOpt(optProb)
# optProb.addCon('cruise_cl_con_'+asp.name, lower=0.0, upper=0.0,scale=1.0)
# optProb.addCon('cavitation_con_'+asp.name, upper=1.0, scale=1.0)
# optProb.addCon('disp_con_'+asp.name, upper=1.0)
# optProb.addCon('ks0_con_'+asp.name, upper=1.0)
# if 'multi' in args.material:
#     optProb.addCon('ks1_con_'+asp.name, upper=1.0)
    # optProb.addCon('ks2_con_'+asp.name, upper=1.0)
    # optProb.addCon('ks3_con_'+asp.name, upper=1.0)


funcs = {}
funcsSens = {}

AS(asp)
AS.evalFunctions(asp, funcs)
AS.evalFunctionsSens(asp, funcsSens)
AS.checkSolutionFailure(asp, funcs)
if gcomm.rank == 0:
    print(funcs)
    print(funcsSens)

dh = 1e-4

# Testing structural variabls

if flags[structID]:
    nDVs = FEASolver.getNumDesignVars()
    xstruct = numpy.zeros(nDVs)
    FEASolver.structure.getDesignVars(xstruct)
    print('xstruct dvs:',xstruct)
    xstruct_2 = numpy.copy(xstruct)
    xstruct_2[0] = xstruct_2[0] + dh
    FEASolver.setDesignVars(xstruct_2)

funcs_struct = {}
funcs_struct_fd = {}
AS(asp)
AS.evalFunctions(asp, funcs_struct)
AS.checkSolutionFailure(asp, funcs_struct)
for func in funcs.keys():
    if func == 'fail':
        funcs_struct_fd[func] = funcs_struct[func]
    else:
        funcs_struct_fd[func] = (funcs_struct[func] - funcs[func]) / dh

if gcomm.rank == 0:
    print('struct :',funcs_struct_fd)

# Set back the dv
if flags[structID]:
    FEASolver.setDesignVars(xstruct)

# Testing Geometric variables

xDV = DVGeo.getValues()
xDV2 = copy.deepcopy(xDV)
# if gcomm.rank == 0:
#     print('geo dvs: ',xDV2)

funcs_geo = {}
funcs_geo_fd = {}

for i in xDV2.keys():
    if 'sweep'in i or 'twist' in i or 'chords' in i:
        for j in range(len(xDV2[i])):
            print('twist %d'%j)
            xDV2[i][j] = xDV2[i][j] + dh

            # set DVs
            if gcomm.rank == 0:
                print('geo dvs: ',xDV2[i])

            DVGeo.setDesignVars(xDV2)
            key = i + '%d'%j
            funcs_geo[key] = {}
            funcs_geo_fd[key] = {}

            AS(asp)
            AS.evalFunctions(asp, funcs_geo[key])
            AS.checkSolutionFailure(asp, funcs_geo[key])
            for func in funcs.keys():
                if func == 'fail':
                    funcs_geo_fd[key][func] = funcs_geo[key][func]
                else:
                    funcs_geo_fd[key][func] = (funcs_geo[key][func] - funcs[func]) / dh
            # reset DVs
            xDV2[i][j] = xDV2[i][j] - dh

    if 'shape' in i:
        xDV2[i][0] = xDV2[i][0] + dh
        DVGeo.setDesignVars(xDV2)
        key = i + '0'
        funcs_geo[key] = {}
        funcs_geo_fd[key] = {}

        AS(asp)
        AS.evalFunctions(asp, funcs_geo[key])
        AS.checkSolutionFailure(asp, funcs_geo[key])
        for func in funcs.keys():
            if func == 'fail':
                funcs_geo_fd[key][func] = funcs_geo[key][func]
            else:
                funcs_geo_fd[key][func] = (funcs_geo[key][func] - funcs[func]) / dh
        xDV2[i][0] = xDV2[i][0] - dh


if gcomm.rank == 0:
    print('AD')
    for i in funcsSens.keys():
        if 'tip_u' in i:
            print('tip_u wrt.')
            print(funcsSens[i])
        if 'ks' in i:
            print('ks wrt.')
            print(funcsSens[i])
    # print(funcsSens)
    print('step = %f'%dh)
    print('struct')
    print(funcs_struct_fd)
    for i in xDV2.keys():
        if 'twist' in i:
            for j in range(len(xDV2[i])):
                key = 'twist' + '%d'%j
                print(key)
                print(funcs_geo_fd[key])
        elif 'chord' in i:
            for j in range(len(xDV2[i])):
                key = 'chords' + '%d'%j
                print(key)
                print(funcs_geo_fd[key])
        elif 'sweep' in i:
            for j in range(len(xDV2[i])):
                key = 'sweep' + '%d'%j
                print(key)
                print(funcs_geo_fd[key])
        else:
            key = 'shape' + '0'
            print(key)
            print(funcs_geo_fd[key])

