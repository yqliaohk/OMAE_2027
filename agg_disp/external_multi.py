
cavitationAreaRatio = [2e-5, 2e-5, 2e-5]

if args.case == 'asymm':
    if args.ratio == 3:
        CL_stars = [0.2, 0.3, 0.6]
        V = [24, 20, 17]
        if os.getenv("CONDA_DEFAULT_ENV") == 'py2':
            cavitationAreaRatio = [0.01, 0.01, 0.01]
        elif os.getenv("CONDA_DEFAULT_ENV") == 'cav':
            cavitationAreaRatio = [2e-5, 2e-5, 2e-5] # test new cavitation formulation 3
            # cavitationAreaRatio = [1e-6, 1e-6, 1e-6] # test new cavitation formulation 4
        elif os.getenv("CONDA_DEFAULT_ENV") == 'cav2':
            if args.grid == 3:
                cavitationAreaRatio = [2e-5, 2e-5, 2e-5] # test cav2
            elif args.grid == 2:
                cavitationAreaRatio = [1e-5, 5e-6, 1e-5]
        cavitationnumber = [0.35,0.5,0.7]
        Weight = [0.3,0.6,0.1]
        if args.section == 'e1127':
            if args.material == 'composite':
                alpha = [0.691697, 1.168451, 4.236580]
                bdfFile = inputDir+'eppler_partitioned_11664.bdf'
        elif args.section == 'naca0009':
            if args.material == 'composite':
                alpha = [1.799979, 3.027509, 6.507123]
                if args.grid == 3:
                    bdfFile = inputDir+'fullscale_11664_partitioned.bdf'
                elif args.grid == 2:
                    bdfFile = inputDir+'fullscale_62208_partitioned.bdf'
                # bdfFile = inputDir+'fullscale_62208.bdf'
                # bdfFile = inputDir+'147.bdf'
            elif args.material == 'aluminum':
                alpha = [2.204611, 3.430700, 7.054000]
                # bdfFile = inputDir+'fullscale_11664_partitioned.bdf'
                if args.grid == 3:
                    bdfFile = inputDir+'fullscale_11664_partitioned.bdf'
                elif args.grid == 2:
                    bdfFile = inputDir+'fullscale_62208_partitioned.bdf'
            elif args.material == 'multi_carbon':
                alpha = [1.805179, 3.032308, 6.513420]
                bdfFile = inputDir+'multi_20064.bdf'
            elif argd.material == 'multi_mixed':
                alpha = [1.776440, 3.003544, 6.472913]
                bdfFile = inputDir+'multi_20064.bdf'
        else:
            raise Exception('Unknown section')

    elif args.ratio == 4:
        CL_stars = [0.2, 0.3, 0.6]
        V = [28.0, 24.0, 20.0]
        # cavitationAreaRatio = [0.05, 0.05, 0.05]
        cavitationAreaRatio = [2e-5, 2e-5, 2e-5] # test new cavitation formulation
        cavitationnumber = [0.3,0.4,0.6]
        Weight = [0.3,0.6,0.1]
        if args.material == 'composite':
            alpha = [1.545337, 2.713141, 6.115460]
        elif args.material == 'composite2':
            alpha = [1.321377, 2.451103, 5.736092]
        elif args.material == 'aluminum':
            alpha = [2.114739, 3.309634, 6.885146]
        else:
            raise Exception('Mesh for ratio 4 multilayer not available yet')

elif args.case == 'symm':
    if args.ratio == 3:
        CL_stars = [0.0, 0.2, 0.6]
        V = [20, 20, 10]
        # cavitationAreaRatio = [0.05, 0.05, 0.05]
        if os.getenv("CONDA_DEFAULT_ENV") == 'py2':
            cavitationAreaRatio = [0.01, 0.01, 0.01]
        elif os.getenv("CONDA_DEFAULT_ENV") == 'cav':
            cavitationAreaRatio = [2e-5, 2e-5, 2e-5] # test new cavitation formulation 3
            # cavitationAreaRatio = [1e-6, 1e-6, 1e-6] # test new cavitation formulation 4
        elif os.getenv("CONDA_DEFAULT_ENV") == 'cav2':
            cavitationAreaRatio = [5e-6, 2e-5, 2e-5] # test cav2
        cavitationnumber = [0.3,0.4,2.0]
        Weight = [0.6,0.2,0.2]

        if args.grid == 3:
            bdfFile = inputDir+'fullscale_11664_partitioned.bdf'
        elif args.grid == 2:
            bdfFile = inputDir+'fullscale_62208_partitioned.bdf'

        if args.material == 'composite':
            # alpha = [-3.034697, 0.0, 3.034697] # 0.3
            # alpha = [-2.015068, 0.0, 2.015068] # 0.2
            alpha = [0.0, 2.015068, 7.220397] # 0.2
            
        elif args.material == 'aluminum':
            raise Exception('No alpha for symm aluminum yet')

    elif args.ratio == 4:
        CL_stars = [-0.3, 0.0, 0.3]
        V = [24.0 ,24.0, 24.0]
        if os.getenv("CONDA_DEFAULT_ENV") == 'py2':
            cavitationAreaRatio = [0.01, 0.01, 0.01]
        elif os.getenv("CONDA_DEFAULT_ENV") == 'cav':
            cavitationAreaRatio = [2e-5, 2e-5, 2e-5] # test new cavitation formulation 3
            # cavitationAreaRatio = [1e-6, 1e-6, 1e-6] # test new cavitation formulation 4
        elif os.getenv("CONDA_DEFAULT_ENV") == 'cav2':
            cavitationAreaRatio = [2e-5, 2e-5, 2e-5] # test cav2
        cavitationnumber = [0.6,0.3,0.6]
        Weight = [0.2,0.6,0.2]
        if args.material == 'composite':
            alpha = [-2.713141, 0.0, 2.713141]
        elif args.material == 'aluminum':
            raise Exception('No alpha for aluminum yet')

nCruiseCases = len(CL_stars)
if args.ratio == 3:
    if args.section == 'e1127':
        ransFile = inputDir+'fullscale_eppler_l{}_vol_grouped.cgns'.format(args.grid)
        FFDFile1 = inputDir+'ffd_eppler_L{}.xyz'.format(args.ffd)
    elif args.section == 'naca0009':
        ransFile = inputDir+'fullscale_foil_l{}_vol_grouped.cgns'.format(args.grid)
        FFDFile1 = inputDir+'ffd_fullscale_L{}.xyz'.format(args.ffd)
    FFDFile0 = inputDir+'ffd_fullscale_chord.xyz'
    reference_chord = 0.27
    reference_area = 0.243
    reference_x = 0.18
elif args.ratio == 4:
    ransFile = inputDir+'fullscale_foil_l3_ratio4_vol_bc.cgns'
    bdfFile = inputDir+'fullscale_ratio4_11664.bdf'
    FFDFile1 = inputDir+'ffd_fullscale_ratio4_L2.xyz'
    FFDFile0 = inputDir+'ffd_fullscale_ratio4_chord.xyz'
    reference_chord = 0.36
    reference_area = 0.432
    reference_x = 0.24
