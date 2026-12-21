CL_stars = [0.2, 0.3, 0.6]
V = [24, 20, 17]
cavitationAreaRatio = [0.05, 0.05, 0.05]
cavitationnumber = [0.35,0.5,0.7]

if args.material == 'composite':
    # alpha = [1.803141, 3.034697, 6.486084] # l2
    alpha = [1.799979, 3.027509, 6.507123] # l3
    bdfFile = inputDir+'fullscale_11664_partitioned.bdf'
    # bdfFile = inputDir+'fullscale_62208.bdf'
    # bdfFile = inputDir+'147.bdf'
elif args.material == 'aluminum':
    alpha = [2.204611, 3.430700, 7.054000]
    bdfFile = inputDir+'fullscale_11664.bdf'
elif args.material == 'multi_carbon':
    alpha = [1.805179, 3.032308, 6.513420]
    bdfFile = inputDir+'multi_20064.bdf'
elif argd.material == 'multi_mixed':
    alpha = [1.776440, 3.003544, 6.472913]
    bdfFile = inputDir+'multi_20064.bdf'

ransFile = inputDir+'fullscale_foil_l3_vol_bc.cgns'
FFDFile1 = inputDir+'ffd_fullscale_L2_new.xyz'
FFDFile0 = inputDir+'ffd_fullscale_chord.xyz'

reference_chord = 0.27
reference_area = 0.243
reference_x = 0.18
