CL_stars = [0.2, 0.3, 0.6]
V = [28, 24, 20]
# cavitationAreaRatio = [0.05, 0.05, 0.05]
cavitationAreaRatio = [0.03, 0.03, 0.03]
# cavitationnumber = [0.3,0.4,0.6]
cavitationnumber = [0.4,0.5,0.7]


if args.material == 'composite':
    alpha = [1.545337, 2.713141, 6.115460]
elif args.material == 'composite2':
    alpha = [1.321377, 2.451103, 5.736092]
elif args.material == 'aluminum':
    alpha = [2.114739, 3.309634, 6.885146]
else:
    raise Exception('Mesh for ratio 4 multilayer not available yet')


ransFile = inputDir+'fullscale_foil_l3_ratio4_vol_bc.cgns'
bdfFile = inputDir+'fullscale_ratio4_11664.bdf'
# bdfFile = inputDir+'147.bdf'
FFDFile1 = inputDir+'ffd_fullscale_ratio4_L3.xyz'
FFDFile0 = inputDir+'ffd_fullscale_ratio4_chord.xyz'

reference_chord = 0.36
reference_area = 0.432
reference_x = 0.24