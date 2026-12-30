"""Finite source-bound operation proof for the eight previously isolated art guards.

Every lexical block/read call (even both sides of branches and code after a break)
is counted for all enclosing constant loops. Coordinates use interval arithmetic.
Accepted exact hashes deliberately pin sources; no generic exception to the
ordinary scoped proof, no ability to change source silently.
"""
import ast,hashlib,re

PINS={
    'fantasy_prism_engine':'cda5a5b9b972c4124167c176fc6c7e52937f14b2f113b0f19d0be25433baaaee',
    'fantasy_echo_labyrinth':'c110826f40f8f35118d7828e3d8d3c7f57d02ee411c53bee22c57426af6d0b26',
    'fantasy_astral_gate':'2511be7ac091d6c3cad3e2375864c45f2f989021afb9a82e675593ebbfd8bf2b',
    'fantasy_ashen_sky_observatory':'bebf0154e5d55d192c36de66b32840a04f77541dc5f30c8afccc1256f41bdad1',
    'fantasy_worldheart_suspended_forge':'910dd80d6bd3270d261f7c0294bdc8cde91f39f5e5a65a0689d0aebdc3979bd0',
    'fantasy_ancient_city':'2a7df460b65f3575b95a76230781ecbad987494c40aaae236b6d0eafa9a1c521',
    'fantasy_canopy_walk':'77db8a1b629fa0a676b061c2cbb5af9ec3822f5b7923366297db2047ff545589',
    'fantasy_dark_citadel':'6dcc96d266e1834c43e69c459f870b6200fe59da95d71c714f4bf7c90f83ec1c',
    'fantasy_leviathan_cage':'11ec086339249d8bd0b5bd9f6e0c6b69b6e598dc267b61a67a94f5fd463f0841',
    'fantasy_sky_burial':'cd375c9ebf9f9fc02e6389b20307a1a47d91ea16a02758a24a1f862c5529c136',
}
# Exact independently generated private marker-only variants; old pinned
# geometry proof stays unchanged. Never accept arbitrary altered sources.
LOOT_PINS={'fantasy_prism_engine': 'fa546753174bc28466ebe9ab4baac3c1e12f272fbf41003944253fdd4b912ce8', 'fantasy_astral_gate': '2c0b587166cca140a7913f5fb0ab1b7c42d7b27ea09b55ced541ff7ec221cf0e', 'fantasy_canopy_walk':'dd5fb3bc23b07807aa7320cb9f61779b0055bfe051662ce15b8d8b763e56f020'}
# Explicit new Luna source guard, old art pin still accepted.
ART_VARIANT_PINS={'fantasy_canopy_walk':'579c97e32111f006919aadc85736bbe7991db5a3f274a5b100961277a7cd7149'}
# Exact fully composed author test overlay e7eb03cc…, output tree ea1f9efa….
# Only independently verified script bytes admit the existing lexical proof;
# unknown aliases/modified guards remain refused (never generic runtime fallback).
INITIAL_AUTHOR_PINS={
    'fantasy_r16_author_amber_span': 'f9d38ca8bcd9a84143335ff18720e04b135a533a67c4dec7a37c236a7a6d8d86',
    'fantasy_r16_author_astral_sky_citadel': 'f74bda12d8d58e2280a77740a38b0f64cd49a957bf7af9b3a514803fd7fcd7b1',
    'fantasy_r16_author_aureate_reliquary': 'b31fdd50e7a3d84dbf121174d596f1d2e7a35f51958eb8442c78399549c87536',
    'fantasy_r16_author_blackthorn_cathedral': 'c738b816997a9fd87547ddde9b89ad4cb6024f8c7fd26b5529d250221506f0d2',
    'fantasy_r16_author_blueglass_icehouse': 'bd52777d0c20ed8cedf968856bc3d04a89340cc434a5e64893086e74fea42fdd',
    'fantasy_r16_author_boreal_crown': 'cde28f4481236373fd875f4e0aac12f2373329f4bdf464b1bc6ff630333c59f5',
    'fantasy_r16_author_cinderwake_thermal_baths': '93071cf8b731a3444598594ed9f6bb4237a70c60fbeca0ce91420534a01f8099',
    'fantasy_r16_author_cloudbarley_pass': 'cf260b871fe53c24944a962f7fdf55918e2746a02db2a13a77359dd494c08fcd',
    'fantasy_r16_author_coralwake_tidal_archive': '79782b65598e937147a829688e2cdc082811f524942594d81dce06298b24f677',
    'fantasy_r16_author_crown_of_asteria': '38b869bf67ac145934ea5d8173f00419add74af68af8b5a1da5546aa4fc2bd78',
    'fantasy_r16_author_dawnwater_capital': '2be2ad5c5a06c0ad0e7b850e10ef661f6447f5b984e7cbddaba01bf74e2440b2',
    'fantasy_r16_author_deepglass_mine_exchange': '48fb6c3138aa7fe7239103be96e11ce2612a05dcf6a9408f4c51b433d855ac35',
    'fantasy_r16_author_dragon_oath': 'ebc3d942f414acd4d44336dcc1fb6d7c4c57c84728a06017917979d092f13914',
    'fantasy_r16_author_eclipse_necropolis': '8aad01a4864331ea6d2766eeb80e646cadb34a176b4468623ceb5b95f0f3a096',
    'fantasy_r16_author_emberwadi_cliff_city': 'dc0ad57cacc719d709b187e5ce2efd1eb120649fbb04666665e680a8af39ba67',
    'fantasy_r16_author_everbloom_city': '8d11fc50ad6ac1ce4a2556ad4ecfa58324ab7c301e91003c60f971638b889584',
    'fantasy_r16_author_fablecap_canopy_hamlet': 'a05c4ba6fd39690918f3f45966d662b5e426025667eca458f99d4a591282f9d4',
    'fantasy_r16_author_frosthollow_clan_hall': '911e0db639d2f5466d0442308ed4e011071c2637a73696958e95f4b53087bc3e',
    'fantasy_r16_author_gilded_heron_viaduct': '465dd2877b4638e7d212e0e561eee01fec6b1691fcddee2640b8e77feac380ae',
    'fantasy_r16_author_gloamvault_undercity': '0443566c310e434c8732a472eeb926e2b4b489ba1e049108847e8692b1629909',
    'fantasy_r16_author_hollow_star_abyss': 'df9b8fe9a11cd4c382ce8c5782d3b766edef97c0c77e335fbdc0a4d49bdba111',
    'fantasy_r16_author_honeyveil_apiary': '76264750d0ec348fb9428d2152202e437efe3dec8ee6fb158d980f356844520a',
    'fantasy_r16_author_hourglass_gardens': '111270f2519f86f84e4a96d3fea33a9109ecc26067ab1c42fd75f5953c154632',
    'fantasy_r16_author_jadefall_ruins': '5118ff84081d0b235795ec7d9b66d759e96eb0ce4ace1c303ac43f222ee8beaa',
    'fantasy_r16_author_kintsugi_ledger_vault': '71b0f66231312f47b0c388573426eab790e888376779be166993379107127dcf',
    'fantasy_r16_author_leviathan_cage': '5fd21190f4fc280536f7720e2b6e9da982fa75ed15949cdbce2b7f050b33e724',
    'fantasy_r16_author_mirrorwater_abbey': 'b354d5fef29f14221a8d68f8257702b5896d6e2e7f485597eeb4da2c45a33072',
    'fantasy_r16_author_mistfen_stilt_hamlet': '1d0de8a23845f9db46c6223f9b336ad1c4882f30ac38b6c9e07647c898aa17d5',
    'fantasy_r16_author_moonmoth_hatchery': '935a8f0cd5e46f7cecbc9199bfe62dcfba16e533c97b930d078f664671c61636',
    'fantasy_r16_author_moonrift_cliff_sanctuary': 'd57ec2ba2f3b865a7d972a2f95599ee349465a6c8ee9da4be1fdb0c5b2ecfbb1',
    'fantasy_r16_author_nacre_canopy_conservatory': '3283c745852ab6db246893f524876c4dd7edf8e0d8d54d62fa0b75d64f2eebd0',
    'fantasy_r16_author_oathglass_tribunal': '0321b2cfe3eb4830ed8575177d5cb6148198649052f5ae3e4f9e4896023fc70c',
    'fantasy_r16_author_obsidian_crown': 'dcaeef719d8a2d3e02bdabeb9a3316790eb399f43a5ab8678d5be0220745a781',
    'fantasy_r16_author_orichalcum_orrery': '881f8bc19a01720f3ca114b8f79b6a82c584f1d578149777cf6b0d4eefcfd70f',
    'fantasy_r16_author_pearlbreak_shipyard': 'afa2d613da8a65587c87facf3f8d5dc2aaabcc1d7f985dab8756056914863bb9',
    'fantasy_r16_author_petalmoon_tea_pavilion': 'be168d6ce093ea2751b3db982206d789479dfd59bef1c0cc6104a7e494e90a44',
    'fantasy_r16_author_prism_colossus': '1cb9aa48d7eb8310135e4f06bc3dbab9b6f3118f1810fa0325ca40c208c415a9',
    'fantasy_r16_author_rainspoke_mill': '0916410df6dada69c6fb0bc2f18721402a9b0527968ba5426c79160a166a88f6',
    'fantasy_r16_author_ravencrag_fortress': '0bd1341520e680b08a6cc9763d58bfc3e9801ffec35f6c567520d1ad257e8ddf',
    'fantasy_r16_author_rimepass_cliff_town': '44cfd91921f4384102794e5da76efca48f648c840b84c7677d922775c9353867',
    'fantasy_r16_author_rookscar_bastion': 'c46a47f2cb5336f5258189292e9ec102a3ba1645f5a53e524cddcbc58020a569',
    'fantasy_r16_author_runebound_liftworks': '1ffa69c52f2e07e2753dfdf825f37cf51e872d36b1ac386c66bec25679ee1a09',
    'fantasy_r16_author_sable_tide_sanctuary': 'cd5e58d513c2d63418066d3d9eef68e62cc7d72417f51d870970be2263acadbd',
    'fantasy_r16_author_safflower_court': 'cb141e930b76c824540a45a5c7fea072cd186e647c03bffbd1aa35dfc18789f6',
    'fantasy_r16_author_saffron_sandglass_works': '673371cb09e52196695ae821449af90f38c7af4b78c22a1f0cee7fe5e2e01677',
    'fantasy_r16_author_saltglass_caravanserai': 'd233a7e97e91229319e2f5eb0eb0cdb58f6eef6bedd8918bcfd404a712e9dc9e',
    'fantasy_r16_author_silversong_lyric_house': 'c70320b46025f4b4949d23990176b357ac2a6372e1110bbc830e9c1f89905e1f',
    'fantasy_r16_author_sleeping_stone_warden': '42929926163381c8dd4cf70ec1fb54eb0cbcd17f3e95e54521a14cb60d9805c3',
    'fantasy_r16_author_stormglass_observatory': '431472693e595c4e28c00f5d5e7f3a7562fcbd65c5108aa3b0869690959c66d1',
    'fantasy_r16_author_sunring_trials': 'd4b0bb7b5a1fa2e741830cc04ce0346717b4552cc52f000b803d3a4e53edbcc7',
    'fantasy_r16_author_sunscar_pilgrimage': '5c0af9e22ff303cddb7536f5c96321529bba4236a22a270e46eee16c02ff64d0',
    'fantasy_r16_author_thornsorrow_gaol': '6b450ceeadb20cb8fee680c22a73719263580bf9943dbb027c6b10e339ee2af1',
    'fantasy_r16_author_thornveil_courier_aerie': 'd871be3d8a38573b2fc4ca00c74e1bde5b6aa6d62507a925ce0fcee6bc9a007b',
    'fantasy_r16_author_tidebreak_harbour': '791d1c483020a7047ae97f6e55d7387d0e4bfaad931814a46e4fd58c2d2a83db',
    'fantasy_r16_author_vesper_loom_archive': '74342f3b7107c5dd0de4656ff8e59b0d3ba72d3ed3b6b1c4c5981a984b5a28fb',
    'fantasy_r16_author_worldheart_forge': '4d4cdce0107fe10038acc20270abc3d777c6447cdd5547341bb7833cb1abb49f',
    'fantasy_r16_author_worldheart_suspended': '681058a7c19de79cd5f0d92b42203bed51ee73611b8b296f8287595008972f75',
    'fantasy_r16_author_wyrmjaw_ossuary': '43f204225a853c7e2ce5a4b7b2835634cfa2da074193b16ad555c16151c6a12d',
    'fantasy_r16_author_zephyrglass_sky_cloister': '12d6ce4bc1e21d548daaea81d804e6aace865042b13398bf239161d848f067fa',
}
# Exact pinned author successor 0cb35793…, output tree 8e663f69…; original 59 pins retained.
AUTHOR_REV2_PINS={
    'fantasy_r16_author_abyssal_lantern_exchange': '03bff60921ab4dfda70dadef9bea37d75011a3918b8c673a26726326afc16eb2',
    'fantasy_r16_author_aureate_reliquary': 'd12656fa083b0fe7aa4c4ee424c0a117c56c73c0fdd947d4931c8e48699e6ae3',
    'fantasy_r16_author_blackthorn_cathedral': '20d093b7ff579540c4fe5c4612b91e30120b34cbd1a691bdeb60d99e7fd87716',
    'fantasy_r16_author_coralwake_tidal_archive': '9ff778406186b08918c5f1f87583263bb4a794f39e4988af88a6e4538e9a1cb4',
    'fantasy_r16_author_crown_of_asteria': 'aa8f10272c5b7c231f8336a40b94b120b1b5ce5cd48dc37770a50b36209eeff1',
    'fantasy_r16_author_emberwadi_cliff_city': 'd52bb4bbe7ecad5a1bb8f98e725c3974b2d7c4b680b869ad39e265831d1b1080',
    'fantasy_r16_author_fablecap_canopy_hamlet': 'd084624219c02fc253d1841df65de7f450de24defffb5f0982e5d08ade1db237',
    'fantasy_r16_author_frosthollow_clan_hall': 'baded3a5089ce30fc3f1b6966117f19c503a2edb986fa4973ba552e5a3fa8161',
    'fantasy_r16_author_mistfen_stilt_hamlet': '8f2b1baa9b773b106f96a2d1fbe3a7bb1f933949867eeba99f72cd8194aedabb',
    'fantasy_r16_author_moonrift_cliff_sanctuary': '2afbb173d2b017c568a294ca3d9e696640112cab9c954b1e1dfd836c8b7545c9',
    'fantasy_r16_author_oathglass_tribunal': '012b769c5dc95a72407f0d07ccfe10560579d3a219c929e7f979c94d207a0b88',
    'fantasy_r16_author_petalmoon_tea_pavilion': 'c11502d9700c59ee9ea9ed9f9e9c444a4a56338022c629742dfa7c620fdf862a',
    'fantasy_r16_author_rimepass_cliff_town': '0ae9a9cea509516d72422dc62f904584932719a2cbf8c310a98062f4a14e04e2',
    'fantasy_r16_author_runebound_liftworks': 'fab7ba74b4687730315d597e225c1c145e990cedd87a613913390a486266f8c2',
    'fantasy_r16_author_saffron_sandglass_works': '8245b2f8193c08a074a6fc3c8986ccb61f34042ae450e498e60e85fb84e43d28',
    'fantasy_r16_author_siltreed_canal_gateworks': 'b6fea153b04e797e36ef00e2319fb2bf1f2bd54ad67aa3a70a1f5da68e4cb970',
    'fantasy_r16_author_wyrmjaw_ossuary': 'be214952f7c355a88ad736efd93df586483e872084a9a6c8f839c906f3342eb2',
    'fantasy_r16_author_zephyrglass_sky_cloister': 'e1a691355e9861725f963b5271b6cef7269413fbc296c3efd675a44ab8b236f1',
}
# Exact pinned author successor 7c8578f9…, output tree b08ea355…; previous source families retained.
AUTHOR_REV3_PINS={
    'fantasy_r16_author_gloamvault_undercity': 'a25a6c53662280c41ca3c336f5a11e2a98a78a2cba69601df583d80d9f1e80c5',
    'fantasy_r16_author_ravencrag_fortress': '28ad6ac2602d90f613d315a8c1079fe4787ecfd3c9bac5172351503bf1e5e347',
    'fantasy_r16_author_starfall_shard_sanctuary': 'd2b65c361228a91c867f7aa6e35ef75aab861414acfff0ea032913f5ebf2e6df',
    'fantasy_r16_author_umbral_choir_labyrinth': '04bd99739d647884e8b912dd652850acd0039c2065da2e3fc1e1860094e0cf88',
    'fantasy_r16_author_velvetstar_marionette_theatre': '38622c3a53a4d22c617ccbd6d2081a9a80aaf77351233448207a44be0754dda6',
    'fantasy_r16_author_windlace_crane_court': '701b5892f65ac8b121fbbde498e3a08ee0553ba5509a470e01f4563f7b693b81',
}
# Exact independently composed 79-author successor d9eaaba4…, tree 08316525….
AUTHOR_REV4_PINS={
    'fantasy_r16_author_ashenbell_foundry': '9c16fb8e8995b3ca8c919a4dc89214966b7d3b2f7ae0d7dfa5b74025dd34676b',
    'fantasy_r16_author_aurewind_skyport': '5317e1854d8d05183c370a4810a43fe54cbf366f404203cc7637f7d565345e3a',
    'fantasy_r16_author_blueglass_icehouse': '020d397099ee49bfa0f3e2b60be9ed0ee6ad42ea194020d821b255b4a8a7ed09',
    'fantasy_r16_author_cloudbarley_pass': '680cd8fe70fe54400794b536fdf180c14fa47cf74adc59720d7a58a9c7144ced',
    'fantasy_r16_author_copperleaf_royal_mint': '7ec01095c6c6df7f0c34e3315713b74ae454189cc1efabbc69bc2655c62128df',
    'fantasy_r16_author_duskpetal_lantern_district': '904d3f86a2ca5383d6f7a6479217e2d57063831ec3bce2d8e7c772ac8a34cfa6',
    'fantasy_r16_author_hearthroot_feast_hall': 'ee8823932099548a047f3a91076ddeff5051b095d93cd17f25f55586f6de9171',
    'fantasy_r16_author_inkspire_arcane_academy': 'eb0868f68a4f3a60a8060afaf1c80a1d2c178e2c4c51fe0725c1f3ed54d729c8',
    'fantasy_r16_author_jadefall_ruins': 'c4b5f04845a1b610fa0bfb3255faaf5fe1b715fa3a2a6d4ad781bbef531fce56',
    'fantasy_r16_author_marblewake_quarry': 'db7cba80188d068fabc1da1eeb8a22e21f07c7ead39bf4a5996df600cf346bb4',
    'fantasy_r16_author_marigold_archive_stepwell': '63ad50a9579f14620782ec2bbf00b801b882c922543597114c7c6966311e2328',
    'fantasy_r16_author_moonlit_aqueduct_gardens': '072d52cfcb64355bf725edc6205bddb3f4a7c141093fec1774ca58a10c74edb0',
    'fantasy_r16_author_onyx_ivory_stratagem_court': '7859bb1dbc00ce660d7606d05ccdb3bd5995703bbb6bc8356432c2770e018ebf',
    'fantasy_r16_author_opaline_shell_court': '375f43b29bc3d44c2ed470562e04809ce9e8f1f3abd170058ab2b633abd1c781',
    'fantasy_r16_author_orichalcum_orrery': '3ece091200dce685f2208629d06ed2b3d67d5d2e6be397576aab4a11120806d8',
    'fantasy_r16_author_rosethorn_labyrinth': '1cce1966fe62ad6e7a98282bc8f08f841f3cba9c65d26b24c804c6210e03276e',
    'fantasy_r16_author_sleeping_stone_warden': 'b557d6ad192248289a66fc6397f792a15940a3b9f12db4e5c1d251f2dd8311b1',
    'fantasy_r16_author_thornsorrow_gaol': 'fb54d7529402f47dd04fd9ee29d1f566ed23789cc23e2a46f58fd6487f897ec7',
    'fantasy_r16_author_tidebreak_harbour': '7507b2d8186993223e0c19de6cb601dc81d1269fdc164733a73c6770a951979d',
    'fantasy_r16_author_valewine_estate': '3ea4cf277039f8ab294be7659cd8a97514b70e77f24243e5d58e8dc62e804746',
    'fantasy_r16_author_zephyra_singing_arch': '76368d7cc2ef9a2841a8767dabce456f55b81b56a99a37172cb059d25dda7e0c',
}
# Exact independently composed 95-author successor 9d6c2acb…, tree a68ed4fc.
AUTHOR_REV5_PINS={
    'fantasy_r16_author_amber_span': '76f16533374b01c2ce404d8d0989d04741967eef20d092e9bfd6633f3f5b5cf6',
    'fantasy_r16_author_ashwood_dragon_stave_church': 'fedf799e3673583deeeca8d39a26833175aa88ac30410f152b95770c2279fb0d',
    'fantasy_r16_author_blackglass_dragon_gate': 'b569cd06bfe996f68ce49fad7d0ccb260d11147018842b9149537129f6c41b4e',
    'fantasy_r16_author_celadon_rice_shrine_village': 'c6e6cffc25581cac2d67ae7ce76b21ab2440a994af74d9cadb08e84fc6c98c5c',
    'fantasy_r16_author_deepglass_mine_exchange': '39d62c58aaaa75a3e02f422dac502376de9e7ba663441cd97c9c6d9f25873f72',
    'fantasy_r16_author_emerald_peacock_court': '615351edce732bd358cd8248abfd26d1de49dfe8fd8c89da925d5d0d2bb3703d',
    'fantasy_r16_author_gossamer_spire_silk_guild': '06d4f1b87af1fe349b039b731a507601cd17422c629109683bc02ab5eef33454',
    'fantasy_r16_author_midsummer_carousel': '7682819605b8d0cd2d12fbc57b69c75003f8e7ad1f36f4fa95269eb2054088f4',
    'fantasy_r16_author_mirrorwater_abbey': 'e8965e0e2c7fedff8e62a42e36ce188104e35b62b9e15caed249c71d88aba74c',
    'fantasy_r16_author_mossback_turtle_caravan_hall': 'a952c8e5ab2311f2886d6f64f33b3e68fff7303c46433caaf7a4de297e61ffd5',
    'fantasy_r16_author_nimbus_hollow_flying_district': '43532eceaa64ab2acffa5ca0c8454f01112231c1d3525778fdb3f77bc23cb6cf',
    'fantasy_r16_author_ochre_falcon_stair_sanctuary': 'e5493bbd5dd4ea0c4fcf6e2d84fc1f8b74cf9cf99773d16ceed1842ba56d1afe',
    'fantasy_r16_author_pearlbreak_shipyard': 'fd74ea19bc4e60e5d1c6cc8bee75d8885dddea0f9f1243f1a8a2b849de6660d0',
    'fantasy_r16_author_pearlward_sunken_observatory': 'daa7c2e00af3efa3b600868bcb8559f401593da48132f34bbef4fa436511ad88',
    'fantasy_r16_author_quillstone_postal_exchange': 'f52c446e44696c71c226452735f9dfebc410cfb55c515ae513f47f4ddb8d996c',
    'fantasy_r16_author_roseglass_herbal_cloister': 'e03528cddceec3a5eec2198d0479ee49ea4d53d318b01dfe8de78357256da5ee',
    'fantasy_r16_author_sable_tide_sanctuary': 'e02f6c5ada73577771a9ab47af09c4bc1bf6cdb5f5fc2c3d4df9dc7f24689cff',
    'fantasy_r16_author_sablefire_caldera_fortress': '49b7b7f390199e48b918eaa3ca038b7b1dade3b690d3bd8265cb96d03442be65',
    'fantasy_r16_author_silversong_lyric_house': '7416fb15d0f17af791a80cbc7405a0125d5421df4f46effa8727ca8df5aab1b6',
    'fantasy_r16_author_starling_bellflower_hospice': 'ea7dc7f4303b57f60e831fe87582917b76c89ea5c269464ea5ddebd3b7f66540',
    'fantasy_r16_author_sunscar_pilgrimage': '8ac9be0561a5d17f96057f4156074a5f3f1048e551f48eeafda93acf94b62aee',
    'fantasy_r16_author_thistlewick_crooked_apothecary': '821d3c5f9142c74bc7548e8d40e25d8585794e16925e2a64191343179a82bfc5',
    'fantasy_r16_author_vesper_loom_archive': '30d775222f19ab1a45a6e6f61fdb4a16a9464b6b504e55791c76de80e3cfa0e4',
    'fantasy_r16_author_winters_crown_ice_palace': '1e158bfe11151eb432b4812580c24a333ffdd605b6a981975d1c0b2f6387ae5f',
}
# Exact independently composed 117-author successor 4fbb82c1…, tree 86542d4e.
AUTHOR_REV6_PINS={
    'fantasy_r16_author_aurelia_hanging_cliff_city': '67a664cdb4c1d970c52b3c25552e3cc40e080219c65e378ee136d9dbda96417d',
    'fantasy_r16_author_black_opal_resonance_cathedral': 'f79dd64f488134e095b75d5f50e95594e27d230761fd3b8ec8458ea1eecdb4dd',
    'fantasy_r16_author_blackamber_cliff_mausoleum': 'e86f3b17315a3b6e6298af3e5c7ed863988ea8515918eef630d092bfc59c8906',
    'fantasy_r16_author_cinderwake_thermal_baths': '59c9cedb44bee87afb58ebe9b1bb96fe4db4a0c4684323f7615c75af64b0d23c',
    'fantasy_r16_author_coral_starfish_harbor_guild': '0813fccb3e6131bfd0e6f7f3941dd5428a00961d50059615a881e48716da60c0',
    'fantasy_r16_author_cypress_nine_tier_pagoda': '3747251649eb967833975e9a8df792d9c3840d8b797b10684b1933916f5df77c',
    'fantasy_r16_author_dawnforge_anvil_guild': 'f019f281b0eed47e2259b2d42f57ff0f5f455c954fdac934512c4ada0383ea5e',
    'fantasy_r16_author_duskglass_star_compass_citadel': 'e88aab131b0f2ceb4879a3859dac62012a8b3603ed69eff3c72a3130bc436af9',
    'fantasy_r16_author_fivefold_hand_sanctuary': 'd0f061d70ecc0cbbc0e0791a9f28c117a609d4192f9477839f5000d9d46622db',
    'fantasy_r16_author_frostfall_terrace_abbey': '798356be33cb222679a9a841d39b1767209eaf9119bbfe61fa0a7d2e70c4ef7a',
    'fantasy_r16_author_heliodor_lantern_citadel': 'e3503d74a6818da94050c5c0d88bfe4b0ee8a60aa67421d040f1c45a33f9d6a0',
    'fantasy_r16_author_honeyveil_apiary': '83f3134c2b21ea3309e14e659327dd7edd1e9b277f62b3802864e5add2ea53b3',
    'fantasy_r16_author_ivory_codex_hall': 'ff46a55eab3637d7f44edfeaed7ba480d751fc80dfc06e1e2a538f0bc79d12f2',
    'fantasy_r16_author_ivory_elephant_palace': '75c9b737ec214e5c5acfe9f5c168e4c1ad93bd936ffea093aad5263a27e42fb5',
    'fantasy_r16_author_kintsugi_ledger_vault': '02db3296e0ee1eee52e00a938ed7e23549ea7e7fc58b560c453bcd4737c9558e',
    'fantasy_r16_author_moonrift_cliff_sanctuary': 'e77d6866660222a263dffbb3a6307bcd834fbad541f7601859c0eed81c9f5174',
    'fantasy_r16_author_morrowveil_labyrinth_castle': '8db71a1d2486397f8cd9d71159e71d858f9f192f1971edb0551896b4754f6e68',
    'fantasy_r16_author_nacre_canopy_conservatory': '7b93bd355d2cc26a86d4f9aa6b0381e8475c4960e5f8bf33c6a7fefc3c9d67aa',
    'fantasy_r16_author_northwind_longship_mead_palace': 'd4230a7fad24236ee6daaf354d4b1ef8cf77ea76002993745048875f45dee3e4',
    'fantasy_r16_author_obsidian_spiral_archive': 'faa917a7de59d6061b15fb145178c5b7f2530431bd1223ec5b42d0dacb663850',
    'fantasy_r16_author_ochre_amphitheatre_forum': '1988fbe75a506de4ed6b64d5f58ff0b3e054983bb0f3377c4098ca66b8bcca21',
    'fantasy_r16_author_rainspoke_mill': '757db8a1e09838b501d2ece71d2ef1b8449e7f517b40fabe7e6aace7d6f3a63a',
    'fantasy_r16_author_rimepass_cliff_town': '6c62e7040d86f226138d6b0ec205cb656dbe1edab85e2c66f0bbcaab7becb282',
    'fantasy_r16_author_rookscar_bastion': '94f918baf80c7507b2dcf48395b73f65ea0d61b9b1f75181c4cbefeb2d90896e',
    'fantasy_r16_author_rosewood_root_maze_sanctuary': '5cdab276a1cf513d060ee221e13c58196eda4a903a8d70c6d76c4bcd0826e777',
    'fantasy_r16_author_saffron_windcatcher_palace': 'e03ca92811f2b7663f47bf1f7400c56a7fcc2f9656538a375521604c74581aaf',
    'fantasy_r16_author_saltglass_caravanserai': '270da6d1830cfa6945af55314fadce3eb91cf140d245b16e2f6c4b75e0b5e74f',
    'fantasy_r16_author_serpentcoil_canal_citadel': 'dc5faab51c05b1a15cdddbece446c3573c3516de25197d9c80f2fd48b92f3e23',
    'fantasy_r16_author_seven_sluices_hydraulic_citadel': '3033568fa7075feb7bdab270c8ca585f99c2df6c0c13daf2a8aeb6a82f03c5a6',
    'fantasy_r16_author_silver_crescent_moon_palace': '0f3f8369f3ab181650416778f8269685b081c74c720dbc84fd8f2c3b372deb8e',
    'fantasy_r16_author_thornveil_courier_aerie': '3aa8e40bcb493c076508aa816dcac9488bc573a7a10e81bf8f0d8271a3deb9f5',
    'fantasy_r16_author_violet_geode_mountain_academy': 'd34ab58c300cc8529c577f3f4bf02bef9f4050648e6f2fa20764e724f66c3479',
    'fantasy_r16_author_wyrmjaw_ossuary': '457f95e70f7e63dc308b98d95010786c0708ab4eb1dfc84ddbacb4112d17e616',
}
# Exact independently composed frozen151 author source a7ad775b…, tree aea2b0fb…
AUTHOR_REV7_PINS={
    'fantasy_r16_author_amber_honeycomb_fortress': '848ecf24d6372869d032c53c141ffe6d89a826bf912a598b95afc53a8f949df8',
    'fantasy_r16_author_amber_seven_gate_labyrinth': '0ca7ae5101e6691e26f36f5c23d173dbcf409b9d53fddb0c8eefe3c714814048',
    'fantasy_r16_author_amethyst_rootshaft_mining_city': '5255fd33f3d3d635940f04fde633cfd94a3d9c3f78ebc2964a845f1845cca5b4',
    'fantasy_r16_author_ammonite_fossil_university': '84e2f65f0d8e573fd137135bafa765a91edeb6e5f2315a692ee33a683824e047',
    'fantasy_r16_author_aureate_reliquary': '91792dd31eb52a68f6d28f1a36566dd00302f53889df125324b4be5afa33f12f',
    'fantasy_r16_author_bamboo_rainleaf_tea_academy': '978a43f5cc68e239fd6b06f07ad95003d8d3b4008a15f11af8a5fd34b552b99a',
    'fantasy_r16_author_blackrose_lantern_city': '937468392b2bddb2f9aba4e138d39315036455735b9521b8247d45c7994a2691',
    'fantasy_r16_author_blackthorn_cathedral': '33a7b9b1d744af6b875b4d492648892f36a2cd47e17739b0175fbdbb2c682404',
    'fantasy_r16_author_cloudseed_arboreal_repository': 'a6594dfb44608b80dd2449b31a671cc14f3f3c2004d25d135368f71538d4f179',
    'fantasy_r16_author_cobalt_octopus_archive': '2996e484c5bd8d80e7864e75bc3a9f3d2ca277f98bc792a7dcfdb6b7499af311',
    'fantasy_r16_author_coralwake_tidal_archive': 'bca2d3319f94f80d787f9efe026cc688893905a38cba5b6d3e2270bd3d59cd55',
    'fantasy_r16_author_crown_of_asteria': 'fb96fb8c82081dbe0ae8f0393a8c8c61abb7920ec8725200642dd22922aaaf88',
    'fantasy_r16_author_diksam_windglass_beacon': '4bc7ca85623039902cb2f3ed32e116a17094a5b7d7aa0dd9aeb059a1ce4d5efa',
    'fantasy_r16_author_emberwadi_cliff_city': 'b6a51f04495e43d7a5557f457aeba00e6dcf35f075a4e0030cc13f83a4661521',
    'fantasy_r16_author_fablecap_canopy_hamlet': '9b9111c97b4b0c12c15d53fd837cfc37f98483923c4d0b388197b78a1f4dcb97',
    'fantasy_r16_author_frostclock_guild_market': '216df956a65def8dd63a8e880b8d857227510a841152ecaf6986813fb9520f1a',
    'fantasy_r16_author_frosthollow_clan_hall': 'cea6a993ec6d15574372823c36b6656feb3bbb1e0c703055a3a7b4845ae76f2b',
    'fantasy_r16_author_gilded_artificer_vault_labyrinth': '485f4ce25238f9237d66067f21251d4ba0d94a6de2402aa00cbffc04da814126',
    'fantasy_r16_author_gilded_heron_viaduct': '40dc98591c51a0e77790c3be43c394ca0ff3715464295a418137a756419c0b52',
    'fantasy_r16_author_golden_phoenix_ascension_citadel': '7710aa53df042139f9b8e2e70c72d02b1dcc37be5dbf36b57a0067f5741db0d7',
    'fantasy_r16_author_golden_scarab_tomb_city': '01f0d8352d175c927e1b8eed07868d3959393741ac2c6e1674270d8f5dbcdc81',
    'fantasy_r16_author_ivory_ninefold_bridge_city': '11ac009177d29aedf48048065e5d0efedeab0235007d3ee9369fdd4ae01518c4',
    'fantasy_r16_author_jade_lotus_water_sanctuary': '6d0dda0771e1719456f59595bfe8b42d5a84661cac1d1609ea4cf099f5913e3b',
    'fantasy_r16_author_jade_rain_pyramid_city': '6d00fddb008d97d28200947606bfb4ff318b5f1c492be6aa6d54b595e82bc3ef',
    'fantasy_r16_author_lapis_cascading_garden_palace': '1e60deeb2825c4ef9b306693ef53c1194e70f326906653ed6e5883e4f8673e37',
    'fantasy_r16_author_mariners_gable_canal_exchange': 'fdbcffe87624af9500f5cb36eafd4363ffec832796a92acf7549dcc169948188',
    'fantasy_r16_author_mistfen_stilt_hamlet': 'b7cb01440db54b6f11cbaeabb6775ab77c1ba913c848bb84221c6d9e89f27a85',
    'fantasy_r16_author_moonmoth_hatchery': '46fa7741df185da349a372b21d4547aad1a9bd7f077222a07937b5679c7e6de0',
    'fantasy_r16_author_mycelial_alchemy_undercity': '43fd6c74fabbf388cf0a257fd204b70d4b9292b20bf370c5bf9a72b76c37a4a4',
    'fantasy_r16_author_oathglass_tribunal': 'ed71055e8618f96469b0180459a950a197eaed3174e1508a1a60709145c7555a',
    'fantasy_r16_author_obsidian_scorpion_bastion': '4e05a574fc95df255ac695a0b3421b6d69c62d32a59b84def4221dc2949c6f4d',
    'fantasy_r16_author_orange_desert_mosaic_guild': '36f517e64328e97171b0c5049d3a7392803972d67ca0c1da2398aa2367514b33',
    'fantasy_r16_author_pearlescent_tide_shell_theatre': '1b3aff0bb8caf4ce504b47745d2cfbbd1c3fa46707fccdf58f32b12e7bacd155',
    'fantasy_r16_author_pine_barrens_sawyer_guild': 'aa7f7123e337bee7fdf0def6cb1d91e6a2d993f339fc81dd2359a93902e5858a',
    'fantasy_r16_author_red_desert_ruby_gate_bazaar': '56f335ab1a17dfdd39228cc2068e961caf4f130eab3d5dc4ad1c5c3f7b181829',
    'fantasy_r16_author_rocky_desert_camel_hospice': '16b93b24f465607952f6861ea123a92113bc505ff1d271dc4da3074d2158792f',
    'fantasy_r16_author_runebound_liftworks': 'ab38d573f3beb67487b6d4c66f49d0aee84728e0905bddde0b26e71a2db86545',
    'fantasy_r16_author_safflower_court': 'aa478cfbb6c25728d76a2a75d8e00286551461ad8f83ec3fc9d6a0d7a806e448',
    'fantasy_r16_author_saffron_sandglass_works': '63fba2c4c59e2764e263b0f58d66fa24f9fb6f568812e3a30ffec53ebcd9a162',
    'fantasy_r16_author_savanna_sundial_caravan_court': 'a19f4188d5dc62ad7988c6e4559bb332554843e557fb981b67c5b849b4bec423',
    'fantasy_r16_author_siltreed_canal_gateworks': '8bda33fbd65c992db62b24aa4384a4b7de7abed6f60431286da6adc5a9ad1708',
    'fantasy_r16_author_silver_birch_seven_cupola_monastery': '07b1a85574b083e182ea8b4f04eb308f0b68000fe285924655f7242ba1d91811',
    'fantasy_r16_author_snowy_badlands_icebound_rampart': 'c23f5f9abbaf943cdc70427d7f4b52eb78dceaacf9e1a65be10d72d22fb59d33',
    'fantasy_r16_author_staghorn_crown_monastery': '63d01a425d1a8485f6ac68da68fabf120d954256993e7925740ac64ccfa82e32',
    'fantasy_r16_author_starvine_hanging_vineyard': '870ba882fbfd7c193e72d3983b4e3d73749e8278110452693551b6694eca3dcd',
    'fantasy_r16_author_steppe_falcon_caravan_belfry': '73187b67151c99fbcd8be7d325ce42b5a059fa340c4b0e1456a5604d5cb2416a',
    'fantasy_r16_author_steppe_silk_crown_bazaar': 'baa5b3e560a515f0a8a12bbb84e915cc51419849951ffab137f36d530f47a7a9',
    'fantasy_r16_author_sunring_trials': '10e643f1c8eea64e554b666648b141391326a6ba334ebea083e954a36d408b1b',
    'fantasy_r16_author_sunstone_kiln_district': '86ba7db27283481dbf48aa4ba8226c31333471fb6bd48b56fb36420b8fa443f8',
    'fantasy_r16_author_tundra_aurora_sled_refuge': '4a98b2813af3a7cc6ef1b2e4fdbc64f9d1bed8b008137fd7dc19b2a5795c19e4',
    'fantasy_r16_author_zephyrglass_sky_cloister': 'ad5f930e3cd97b94ca068e3cde2b19519553c7ac4c38cc82e9e1132fbb69d719',
}
# Exact quality20 candidate c48f5a10, tree 94763ca9a669baef56423694eba601411af384575b6015e0e4acb093b8b590e9
AUTHOR_REV8_PINS={
    'fantasy_r16_author_amber_seven_gate_labyrinth': '0e69520830cece4101832e54dfee907444f298aac4134bc3cdba81a9aa046a41',
    'fantasy_r16_author_ammonite_fossil_university': '54c4bfcb445d021be707f062a4f22bfd545bdd3b0c93185386a309bfce8054fc',
    'fantasy_r16_author_astral_sky_citadel': 'eb2bc4962c4104f0db440b80afdc6f5a4d23432dd2e17d1f5be71d87028229d3',
    'fantasy_r16_author_aurelia_hanging_cliff_city': '48bbfb4109f6cdda2e59bd0221ef662482cf0e490b1cfdeb0683af07d0fbc73f',
    'fantasy_r16_author_blackrose_lantern_city': 'f7b0dd0510e6c8c33ba421824734d57bd4548d5f0410f94261b45a00ab11141d',
    'fantasy_r16_author_crown_of_asteria': 'e09c0fcb7b58e06b99f0e1b8caf063707c7b003cabb8cae830dd23c75a9f6f62',
    'fantasy_r16_author_dawnwater_capital': '17039744facb0aa696ac61491bf13eb9558abe66819119bbdf0ed9fa1b9b7d40',
    'fantasy_r16_author_emberwadi_cliff_city': 'efe90799493f9729b354b36af444ce8c3dd51f63725c9feee01b63125817e5fb',
    'fantasy_r16_author_everbloom_city': 'a78f800c13538487f49d7493313faff34c2563fe5567b9d20ca8e8b23407fbed',
    'fantasy_r16_author_gilded_heron_viaduct': 'd34aad153f6b8d3f75d3613db1760211c03a9127ea3e8fc3a939fa04ede605f1',
    'fantasy_r16_author_gloamvault_undercity': '5c6ffe85272729b4dc68e3de66b44736b5899569586cdf61779c2a71db74c3a5',
    'fantasy_r16_author_golden_phoenix_ascension_citadel': 'c6ac3e18004008bb7a47a83e21ece2928eacf20be2d05d2c403a89eaad8152c1',
    'fantasy_r16_author_hollow_star_abyss': '89df8bc47a622b656546ce5c503d5ca893574341a28092f7efcff37481d19cba',
    'fantasy_r16_author_ivory_ninefold_bridge_city': 'bf712bf95fdb0c5da3eef84637b927cd1ea68d98e567c35e725a6c57edbbc1f2',
    'fantasy_r16_author_jade_rain_pyramid_city': 'b09fa2d76aad86230b4b60ad124d7cb6405e904b1cef8fe820fbada22193d4f9',
    'fantasy_r16_author_lapis_cascading_garden_palace': 'e17f1ff18f942c8b3602d2078900ce9d1b9e5c3d68e4939603862cf4f81d2076',
    'fantasy_r16_author_moonmoth_hatchery': 'b163fd091235c417bf7a0b7443625b6c8325f64309fa31a1ea1f149406932c77',
    'fantasy_r16_author_nimbus_hollow_flying_district': '5df374c4930a6e9ff3a41a57c162049da0ebd5a93f12cedade96252c4719cb7b',
    'fantasy_r16_author_starvine_hanging_vineyard': 'e9e3b316cd7c2ac26ae2b35378bdae9138489fa7cb530ab2d4fc842815b4fc42',
    'fantasy_r16_author_umbral_choir_labyrinth': '775d830a071939f2aeea52e846b54928a746df3a2cb1c33139a924507627ed46',
}
# Exact canonical rooted_dirt getter alias diagnostic over quality20; unchanged geometry suffix, native revalidation required.
AUTHOR_REV9_PINS={
    'fantasy_r16_author_abyssal_lantern_exchange': '58530accec0d531a837dbeb2518d0e1007517fd08a1f6376fa64119160b4742f',
    'fantasy_r16_author_amber_honeycomb_fortress': '22d351b26bf32259058225c83f6959c27372f7da64cdc2d75902d61822fae81a',
    'fantasy_r16_author_amber_seven_gate_labyrinth': 'e1bd875fc276b242aab2b08af94c7cd69b9e6661563d472445eb461aac51d664',
    'fantasy_r16_author_amber_span': '396f5e8cb5794d2cbf1af388fcbadedfafe815a0b376865cbf95804ba5435e14',
    'fantasy_r16_author_amethyst_rootshaft_mining_city': '1bb0ba978fe4b053ca0e6e06d0be384ab2402688b6bdc9b36f692245f1665249',
    'fantasy_r16_author_ammonite_fossil_university': '8d25cb38b6f61e2d8b3f56a3c9930e1d7ff08d6358f78c6d87e95be2bd4fea44',
    'fantasy_r16_author_ashenbell_foundry': '2605c281ed059cd984f9bea034e844d3f3e99eea388c04b6b20411004f94f097',
    'fantasy_r16_author_ashwood_dragon_stave_church': '38cecc756f5030849bbe77f00cbfed60c44cbba6e635419cf0005800804ad4d2',
    'fantasy_r16_author_astral_sky_citadel': '3385853ea9537008aff7bc32a4d2964d7c22d86dc75b9f5c6a71c0d6484dd0e0',
    'fantasy_r16_author_aureate_reliquary': '6428835f5ac7787e623b351ecd6c2c45e311ccf077976c7a0501c1d28526c263',
    'fantasy_r16_author_aurelia_hanging_cliff_city': '9e5e1f3491d539fdc6f61bb9a1e78f769a33a432fc62015ed5ea3c7a851e145b',
    'fantasy_r16_author_aurewind_skyport': 'e73d45877ea84eadb707c1186461b5cc592d772d9db5c18ceb93a5eb08f89116',
    'fantasy_r16_author_bamboo_rainleaf_tea_academy': '5ba141abb5c1401cdaed00cee385cf4dc232cb0e1ee4da072757e6c0a87900bf',
    'fantasy_r16_author_black_opal_resonance_cathedral': '6f9763fcb4e840affaf0ea401193db3aff9ef164933f2202f51838cf784d69ef',
    'fantasy_r16_author_blackamber_cliff_mausoleum': '0814d3282801a5822dcbf99c85a85d8267883d8ffbf11c39e307af71793e3a3b',
    'fantasy_r16_author_blackglass_dragon_gate': '9117d7ea1640158742c849d31765aeb176c4fea7eabd6045fbd553a89ea4f283',
    'fantasy_r16_author_blackrose_lantern_city': '37df23cefe1817c067a5f244f61ed095741040767b7fe4145410a1059035d71c',
    'fantasy_r16_author_blackthorn_cathedral': '5e4734a24cb250c6da5ced405501dc8021926757a973d130c7d4c595dba33f81',
    'fantasy_r16_author_blueglass_icehouse': '3170d1acd4268200c17d92361839c7ad63955e30e8663288f04eefc1507c2a60',
    'fantasy_r16_author_boreal_crown': '2ebec3f5e231fe9323930c1a897d64b40bcd8800a1e5f9574941b579a18a512a',
    'fantasy_r16_author_celadon_rice_shrine_village': '666068457663cafd304f44fdbe4c9fab9f9a0d01bd458af30bd17b7cd4847601',
    'fantasy_r16_author_cinderwake_thermal_baths': '0825241c91a0a04e5ea61bee0cdbfb7b7a6cae04e55b7c40c684c03942962171',
    'fantasy_r16_author_cloudbarley_pass': '6d50960c46986ba44dd9b0961eebbcd8a70ca9175cd4b652ef7e82d73aa15b6f',
    'fantasy_r16_author_cloudseed_arboreal_repository': 'd545e02125f1da5f8fe18f321d3ac4548dbdc69a93ecb6dbf0c7b24040dd2dfc',
    'fantasy_r16_author_cobalt_octopus_archive': 'd137372e6f246a7279212c4bc265bc59a64f1ca2b8ef9ee4e2d8ba72c820ee92',
    'fantasy_r16_author_copperleaf_royal_mint': '6b918ef288b590ff06ee7dbe066c3693e30851c3d4a6d91f4baf6bea05c51748',
    'fantasy_r16_author_coral_starfish_harbor_guild': '1b46a65e398c5a224d655ae1f09cdd7faabb788f4e28d3502b46d8a097b161a6',
    'fantasy_r16_author_coralwake_tidal_archive': '82857aaedf3893c0f5cf28604426e2b71e3db0490745ac355ba8114a19bf44ad',
    'fantasy_r16_author_crown_of_asteria': '65ba34001aeb7b2b8885c1b97755c76a538d2d25040d4200bb91c3e69568854d',
    'fantasy_r16_author_cypress_nine_tier_pagoda': 'b529c4cdc50d56be59cbacd220db4a5ce0c0bea7b6b4aad66598d6d876425505',
    'fantasy_r16_author_dawnforge_anvil_guild': 'babc664cd0c50f5a99ec7889aa58c62789bda1386b6474b012635fe8f43539ff',
    'fantasy_r16_author_dawnwater_capital': '79df9947ffe9305b6933917481c084728b438bf4e8da714576852867701482de',
    'fantasy_r16_author_deepglass_mine_exchange': '78bd176a98c2db78e52316a3cc733110e6a5a0061c642fe030ebdb662bf66576',
    'fantasy_r16_author_diksam_windglass_beacon': '7b80c08a328733668b1fcc401fd73574530bf923140e94473a45e557555f4d0b',
    'fantasy_r16_author_dragon_oath': 'f2cd0e1861e3f19ebe1f30663490f534f21be23171099e93c53ad2d59dcf9df3',
    'fantasy_r16_author_duskglass_star_compass_citadel': 'fce09248244484dad26323dcf254388cc173591d74128fb76f74356b8721476c',
    'fantasy_r16_author_duskpetal_lantern_district': 'c8a3a9458baa8f600180bc468fdb01e49cf94d03192c6dce4330cbbd2ddd71d5',
    'fantasy_r16_author_eclipse_necropolis': 'cc738f3eba0049d874760a31f2812961f97bd288a8449bdcafde2df3267a2199',
    'fantasy_r16_author_emberwadi_cliff_city': '81a8228da7b5c2eae4e2af5e9a1e465caf6a781fba21d566febb4ccde574009a',
    'fantasy_r16_author_emerald_peacock_court': '42e2e1927d7e83f4392b1e959a3ecb36926af3895099e0ce42761d291a599880',
    'fantasy_r16_author_everbloom_city': '6bb882287fb124f270b5c3b3665efaf7f4d813c8ba1e4f6adb8c9401d4e51fd7',
    'fantasy_r16_author_fablecap_canopy_hamlet': '7e744bf26ea21a2c0947fedea6857b8ad86362b5c49453df168d24cbf7122217',
    'fantasy_r16_author_fivefold_hand_sanctuary': '9060bdc65764e6d747206a95ab1b926fc08f36ce1049c6bcf20099a447b5873f',
    'fantasy_r16_author_frostclock_guild_market': 'b4494c32e01aa60e571fcbc31023d8fb259884cd5df726007e4ce9a057a7a982',
    'fantasy_r16_author_frostfall_terrace_abbey': '5f723b9490a706af2a2dc1f901b988d1d8b380a2553a64658dace13af6687944',
    'fantasy_r16_author_frosthollow_clan_hall': '0d9464d0db50ce88d8d41b220f634273469d8fdee329c5fa5cc28e635d5525eb',
    'fantasy_r16_author_gilded_artificer_vault_labyrinth': '3a7d48e8618abc65ad1a9ed441bdc91b54f78ce805c9275ee90b716013b23a6f',
    'fantasy_r16_author_gilded_heron_viaduct': 'c12ef375639e5bba02c89502a2d9421b1d1f0177cda0d511421c35b3c0b39a50',
    'fantasy_r16_author_gloamvault_undercity': '4fa8b3256e266781b21386b2637615f9b76354e210776b40c5f50d4726eb657b',
    'fantasy_r16_author_golden_phoenix_ascension_citadel': '44879f2e35a995d8538acec7648f70858ff2aac325252a90941561d2bd110a8a',
    'fantasy_r16_author_golden_scarab_tomb_city': '5b280a4f258b5237486be973f57c0be0b4ae4a73953f8870a08e39cf2fcad936',
    'fantasy_r16_author_gossamer_spire_silk_guild': '8baea72b717ac285afa91ae5565d50c339b2df5938571f7782fab1bcb0584ce5',
    'fantasy_r16_author_hearthroot_feast_hall': '9f39c48725c00311f68f4e529bf2d767e4d6b738dfd806d5eb88895d77765d22',
    'fantasy_r16_author_heliodor_lantern_citadel': '9731d2c3c786f0a1ad5d806d4cd1b1c3432cc495afc3d027016aab62174c23c9',
    'fantasy_r16_author_hollow_star_abyss': 'bea4873093bc38d78b5cab4ed334bd998925a6f999297d66d9c40e128b9a8376',
    'fantasy_r16_author_honeyveil_apiary': '96ae1916ce95b801fbe923c1ae67237c9cd114e696e6cb47fc46bfc495e5135a',
    'fantasy_r16_author_hourglass_gardens': '75e8f6f32ff379e72af3393c7fff2c833b9c99f443aae92dbcd85bcee07665e9',
    'fantasy_r16_author_inkspire_arcane_academy': '9215cc759b81134c952c6295b9dc9a3d337f4a492383e3a207cea51a0380a934',
    'fantasy_r16_author_ivory_codex_hall': 'd44bb78b41b129e1b2bbdc014ad48417ea0a90aacf972cfe829b911126ce8958',
    'fantasy_r16_author_ivory_elephant_palace': 'd505e5a59cb4b235b31bbd55bba53f0c529bb20c801974b8f1c21298ea331550',
    'fantasy_r16_author_ivory_ninefold_bridge_city': '0f1874b532c091c6292773cb49f61e860772a135f771913636b0bdd347996341',
    'fantasy_r16_author_jade_lotus_water_sanctuary': '77ff7dbb6a6f743e7090c88b4b8faf90eee2e4dbf276a49a2e9b73a159e36d54',
    'fantasy_r16_author_jade_rain_pyramid_city': 'd26a993a7def1af10d64ce4b4b5bf1f250cc31ae0f278ef462316e0195f20681',
    'fantasy_r16_author_jadefall_ruins': 'db3e245e35d90ff834394b9979398660270320e1a64de8da07ba5a62eaa057e2',
    'fantasy_r16_author_kintsugi_ledger_vault': '0f9b978d8139ffe7fdfc9e4e639a4b052ca4476bc50e8bac1f34901a826d4926',
    'fantasy_r16_author_lapis_cascading_garden_palace': '5c57b7f351d0cf663e6436fe678d00b302f5423f386ec3c9157ad2766bbf21fe',
    'fantasy_r16_author_leviathan_cage': '5eb7158bc06ec80026c88a92db549bc864ad5f62c8a9266629679f9ce088f163',
    'fantasy_r16_author_marblewake_quarry': '2e0208d563b418d4812920ec6fa25efa3c3d51ceec1c9cfdc60efd7674ab3f4b',
    'fantasy_r16_author_marigold_archive_stepwell': '70919667a89e7791785b8008df576ad4b59bd6738ccc12b196eb1073fc94ab80',
    'fantasy_r16_author_mariners_gable_canal_exchange': '82d5e99d877f4e344e882b20e548cb4be786a344250660fa5cf0fc98011a8c07',
    'fantasy_r16_author_midsummer_carousel': '4817f291cccf8a9aec457e24c9805c5c00cda0f2702d7bbff0a31c492bc5606f',
    'fantasy_r16_author_mirrorwater_abbey': 'f750a4b0cf488de8bf6d4168b8ef4af835455be5a049aff3157cb3e7775b142d',
    'fantasy_r16_author_mistfen_stilt_hamlet': '30b66f39fa807b552f48d13c6cdc6f93d3988cfbc975470117278350c5ae11c7',
    'fantasy_r16_author_moonlit_aqueduct_gardens': '9a22efae287bc6f145f31634b360dbafdd1a0bb92ebbe8f17e7a163e52b213f5',
    'fantasy_r16_author_moonmoth_hatchery': '204ce498b4a58a94f245d0dfd8036121545fd32c9cecc08c369b69a9c7fcc2de',
    'fantasy_r16_author_moonrift_cliff_sanctuary': '5b349007c7e38425013371f3a46332cbada28021877a5bc6a86dc290f7597e31',
    'fantasy_r16_author_morrowveil_labyrinth_castle': '7063f36b28e9d4bf20730de1a0fc29f9358088d404758551601c60357e3b8ab9',
    'fantasy_r16_author_mossback_turtle_caravan_hall': '0b7866fa1ed53ad5225ec8e6386da0d8d14c4929f1b973428d914a9189f6aa56',
    'fantasy_r16_author_mycelial_alchemy_undercity': '123d29e5c35899cc362babc8d393f6c773aa95ed27334c3b0fc8190f008a39c1',
    'fantasy_r16_author_nacre_canopy_conservatory': '101623744079fb64f3cdd7854b3902c5c8384b4b9265d4f29bd9040f708c69d9',
    'fantasy_r16_author_nimbus_hollow_flying_district': '85158f782bcb3da5b4af04edd3e947f6bcc5030b37346e70b36de9683b36e948',
    'fantasy_r16_author_northwind_longship_mead_palace': '528ff4eda6270e84529f740d03929196edc0aae60440cb63b4f28025cd081844',
    'fantasy_r16_author_oathglass_tribunal': '20f5330c1af16df0263c31257c3f448a8dd3ca4c12a0dfb20dd993a7a65cdc30',
    'fantasy_r16_author_obsidian_crown': 'c8d3be58053a01767a6f36427a866a772ba799a9080bea7b124af31691577fb4',
    'fantasy_r16_author_obsidian_scorpion_bastion': '3b73281c814258cc1295e43cdb2b937933d7c9117223ff79bc823916edea8032',
    'fantasy_r16_author_obsidian_spiral_archive': '97aad40b58cf97fedca2e75120705892b3dd402485070561e3d615b84aae4276',
    'fantasy_r16_author_ochre_amphitheatre_forum': 'c3c4e0f5e3e66f901fa7f4de3eebfafc3171308a3c9996cf37424bbe5067cd24',
    'fantasy_r16_author_ochre_falcon_stair_sanctuary': 'a51383fb520081f5515bca0f9bce5c95e252a54a51aef3824e7d7d6e87ec4c3a',
    'fantasy_r16_author_onyx_ivory_stratagem_court': '74bbb7b88692211f1c69855f12974805dc73c7cf34fb728515ed5ec2ca137ad8',
    'fantasy_r16_author_opaline_shell_court': 'd87481b5d1478f3d1d91bcc6ee2e002a3b48032f4c1343883eda39089fe83b82',
    'fantasy_r16_author_orange_desert_mosaic_guild': 'd26d457a3eaf95b7ff12cdb0e60d3f63950aa2c099abc8de6b75f902c3d6170a',
    'fantasy_r16_author_orichalcum_orrery': '1484b0f07417d0aff727773193d60eb21037f5f6d57bd61a079b97c66424c20c',
    'fantasy_r16_author_pearlbreak_shipyard': '4b599973ac34c1073b86d7404acb0ae59f9512caf19c9f08b295706b8188be88',
    'fantasy_r16_author_pearlescent_tide_shell_theatre': '7ae7881ca01afe85381df06e51651402ee74084c7d53e65009d29462b11df852',
    'fantasy_r16_author_pearlward_sunken_observatory': '16351f2a8a08f6917714cc2496b5757b560691a8624cbe76e713d590517b3b09',
    'fantasy_r16_author_petalmoon_tea_pavilion': 'eea63d9237fe9fdc1f5ece4a9af96e7b931642baadf1e6f6135c2c1340a385e9',
    'fantasy_r16_author_pine_barrens_sawyer_guild': '4337d8557e742e0d749116bbcd684e22f0d4eca337d4c9dfb93da5bee7beed66',
    'fantasy_r16_author_prism_colossus': '6f2844fd68ade07fb44ff9a1d558127438bae1fc3c0cdebd27cc9a7d221bfa14',
    'fantasy_r16_author_quillstone_postal_exchange': '8f1951bf8abf902d11e0e2c024417f9f33ea8775f0a017b69d69919c6064f2c6',
    'fantasy_r16_author_rainspoke_mill': '46503b08a5f8c67a43971ad37e38000f908b90b3a22c80a95d4b112053170d1f',
    'fantasy_r16_author_ravencrag_fortress': '2324e1c47aca9997623cab91ff2ae245b8ac016c94b8cf8d8a4c7c5b62d5340d',
    'fantasy_r16_author_red_desert_ruby_gate_bazaar': '256d2bba19524da2d50de6310c1c0c608ccfbb5c86d72070d594b16460e14299',
    'fantasy_r16_author_rimepass_cliff_town': '9ee13a3cfbab022ecc55f7ba1ffe44ea81dae9682cc11e40ea095c6532370188',
    'fantasy_r16_author_rocky_desert_camel_hospice': '0343ed4be9cd94a6e7ab02d510c96b5e192a66a9dec13d6c0c72c6e064361aa9',
    'fantasy_r16_author_rookscar_bastion': '0057f30121e72a9f073c73e3078d98b93403a70f367514dfb751f1d7bb98175e',
    'fantasy_r16_author_roseglass_herbal_cloister': '4349228a1f89c46db4955377cfbea5cc5e03338864c3d1eee404c1c038a51bef',
    'fantasy_r16_author_rosethorn_labyrinth': 'aea93f620b6a46c29fb594f572197a0ff9e9be5baf21229581beb07c89506545',
    'fantasy_r16_author_rosewood_root_maze_sanctuary': '02f29a3f063dbe25bf521381f0c8db9c05649ed0d961e33fb09e24666f67203e',
    'fantasy_r16_author_runebound_liftworks': '60bda2adeb427ad696c1b2bd7ea4d7f316a19f947e682f916cb8c56d526d6cca',
    'fantasy_r16_author_sable_tide_sanctuary': '8626d514a4a8a1a9636180d716452c3870bbf5516cb100db4712a7d7701d5dfc',
    'fantasy_r16_author_sablefire_caldera_fortress': '813675d3a88c67c16f8b6761a75ceceaae20ea587bf5cfd9a4db8b44085f3e56',
    'fantasy_r16_author_safflower_court': '792d9b7b5e3b8af88462a65ae6f55a26c83030aeadd7a9b37f8fb1e6991ff8ee',
    'fantasy_r16_author_saffron_sandglass_works': '939941b07cfdbe7ddac4701e657476025e82f1ed09b67de9f10d23eb4d09ace2',
    'fantasy_r16_author_saffron_windcatcher_palace': '54b3e5c08275bcb5e48ed1dc44c825b0a5f59173336419b8a5e3db13ad3d002a',
    'fantasy_r16_author_saltglass_caravanserai': '3f08f3c4dcef61e89ade872b7b27b5acccf1ff6720eb4c8b3ea4d2080bb0819f',
    'fantasy_r16_author_savanna_sundial_caravan_court': 'c203fe374efb30eda12e55a9720b0bf4143acebc807ca9997ba319c38804ced3',
    'fantasy_r16_author_serpentcoil_canal_citadel': '36941d4adb2d0ec3870df3407d8357e90de8d4730986c3d46ee498b70a63e213',
    'fantasy_r16_author_seven_sluices_hydraulic_citadel': '561f868432d0aa6fe83f8be58f0f7305a306c297e054212de89a05a01c982bfd',
    'fantasy_r16_author_siltreed_canal_gateworks': '63d970d9c6f91414dbf29ebd4efe2fdb116e06163d4bf7b5b560c22261f29f98',
    'fantasy_r16_author_silver_birch_seven_cupola_monastery': 'f9002139edcf3be3d1cf8fdd09ade990b57cc74bd942ba7576446a645fcce929',
    'fantasy_r16_author_silver_crescent_moon_palace': 'd5e60141a0161c9901cda730e5389b3de435b6e536212246f009e4debe7d27e4',
    'fantasy_r16_author_silversong_lyric_house': 'eb9c04bc523917c19eb95e82dc0358dfb4f779062aa4502d33abda04d783519d',
    'fantasy_r16_author_sleeping_stone_warden': 'd6f9f366ccb09e86e44d11a7aa5b60ff55e968dfca697934a99d73508fb63701',
    'fantasy_r16_author_snowy_badlands_icebound_rampart': 'd11b7929a8859c9b9749bed5e43721b3824894e244a3ac71e5d0274725ac1c62',
    'fantasy_r16_author_staghorn_crown_monastery': '37308720a3aaafb71f339ea9dd8951f01a462f457e985b8955a92db5c3263eb6',
    'fantasy_r16_author_starfall_shard_sanctuary': 'eccf2b05c81e5337cfa8249ce84270d7a3554526e3a6929e57da132a74cc5798',
    'fantasy_r16_author_starling_bellflower_hospice': '1cbd43c222f8367391aa9e57dfec3c97348923ff68ae7f6655863cd811a9f1e7',
    'fantasy_r16_author_starvine_hanging_vineyard': 'f340346ad7b4c037f1d7d6ebcd682ff2ff427cd5a3bae9d068fe4be465755d1d',
    'fantasy_r16_author_steppe_falcon_caravan_belfry': 'd4f8f637225df91ed1e40d66461e8d640562fca28343623ae73250b59ae2ad8f',
    'fantasy_r16_author_steppe_silk_crown_bazaar': '7ed76e87a51cde766bb31619816d2e772095ee8d9fbd763dd708482d58cf4fc9',
    'fantasy_r16_author_stormglass_observatory': '3e7b8b46ca62a80eb188ae2967f5c191200950cbc5fe995958b3fac5a1a95fba',
    'fantasy_r16_author_sunring_trials': 'cdacf429d8065969e3e3900f3eb1e4e78acbfb293817cf3aad758e908c4b7100',
    'fantasy_r16_author_sunscar_pilgrimage': 'cac1d1310a6f1f0e2dc0f031dd5b6f2e990bfce328417f20fa652c89b5c9734d',
    'fantasy_r16_author_sunstone_kiln_district': 'c3510dbfc034b65a78f37ad8c42d3863f2dadd51a6310dbaca1ecf7ae81dc7a0',
    'fantasy_r16_author_thistlewick_crooked_apothecary': '99ba864f5198bc22e6d370fdc381b49b08a4e678a4c39467a3913b8414ce2763',
    'fantasy_r16_author_thornsorrow_gaol': '756476d9d4b6713494b474523ef474745ad13e19dc9f5c111bdcdf8ea9f26922',
    'fantasy_r16_author_thornveil_courier_aerie': '96f50a85e17a9faedcb3e972348da55e65d6f024c748c233d6a4033d9f4c2135',
    'fantasy_r16_author_tidebreak_harbour': '57f819ddce7d011b5e84d4ac3b08b941b35fac99ee7af48fdb91d96183b4cbfe',
    'fantasy_r16_author_tundra_aurora_sled_refuge': '00d461e5f268e37350a0392a49d05a5d9d41e9c31e44cc8d8293b8dc1c92c70a',
    'fantasy_r16_author_umbral_choir_labyrinth': 'faaa41e17a7539d73bf67e4ad0fa0eddc5912224b2e2fedb665846048cdc2870',
    'fantasy_r16_author_valewine_estate': 'd2546ad1be52a6daa5423666a6267c61ae4676a497e9aafadd5caf31bbae77b4',
    'fantasy_r16_author_velvetstar_marionette_theatre': '892088d2f92334d78349656ef3d3cec19fe0d6f4b855436de5d574deacaefd0e',
    'fantasy_r16_author_vesper_loom_archive': 'ce0ad4e534b35f185d574d74d392eaeb4529cb522bb7d06d4255f8916cc19ac1',
    'fantasy_r16_author_violet_geode_mountain_academy': '247c3d2186b2968638440bfe5bf16de13e81ae43b2c789c26c373e8de34786b0',
    'fantasy_r16_author_windlace_crane_court': '4e26c6944f4e2a22ac3cc1d06d126ce79ac723a929009b3623a4e3f75f3a4f91',
    'fantasy_r16_author_winters_crown_ice_palace': '867bb861eb314242b0d0be90ab8274482ea9b88bf93f052e8c621192277150b0',
    'fantasy_r16_author_worldheart_forge': '9ee32ed3132fdea4dbbc36ff3ea6ab90c03fb16fd88d0115708969a9cb2b3986',
    'fantasy_r16_author_worldheart_suspended': '3f0dcec11187f33f5d1dde4097fa436a671a5b746d6f98a6d437370af5690473',
    'fantasy_r16_author_wyrmjaw_ossuary': '98e6fa31fc3499ded7d1344dd34459fe272a00960f3e926bcefade665092c74c',
    'fantasy_r16_author_zephyra_singing_arch': '6a7e3ec41cd70acd6bed6cb96023e9542a9ce2c6363efd5f5f3c0a6b0676bbb6',
    'fantasy_r16_author_zephyrglass_sky_cloister': '74932805c377943821de8e5d71fb0b10957f9029b776abd6129c33fa67a599ab',
}
# Exact next frozen art canonical alias, source 82f2e2839cd3dcadbdeb19f998795c0621273e6a tree 137642f6c24a8a4c551092b05d15e4f1d5012b829f267b398d0dbcff5f01345b
AUTHOR_REV10_PINS={
    'fantasy_r16_author_gilded_artificer_vault_labyrinth': '05c46d265da1968f6deb04c1d9d5d05cc0b8d0547781ced501ca9819499fbf7b',
    'fantasy_r16_author_heliodor_lantern_citadel': '13bbb2ee6e73cfdbb039013939be58eba2647f0b053667dbaa8fb539141fcd8c',
    'fantasy_r16_author_mariners_gable_canal_exchange': 'ba8ef399a8366b58cfa51c53ae4cecf093bb567e6cd790ce36d5cd15e7cfb888',
    'fantasy_r16_author_morrowveil_labyrinth_castle': '3f96e1fe9cf76ca850f7aed1a1e581cf99330ddf3b25e3f2ee683dcb7683b76e',
    'fantasy_r16_author_mycelial_alchemy_undercity': 'df80a80ae46077ec0b9170a1eb208ff1559ae0a2ad0efbff3c1372e13f6103bb',
    'fantasy_r16_author_obsidian_scorpion_bastion': 'e5301946601ad4fd00b9dc81ed90580bad44d0b23759a2fb2b3aa418fc520c20',
    'fantasy_r16_author_rosewood_root_maze_sanctuary': '741e63bb373a40f6d95f659c6d2d02620c25278c76c18fbe386f1bedf8c17e0c',
    'fantasy_r16_author_sablefire_caldera_fortress': 'a4f7022daec8148ce23a3b336898077c17d22189c8496199951237c397a7eb15',
    'fantasy_r16_author_seven_sluices_hydraulic_citadel': '0f22064e8aad72faf7076e1e6037f033890b87d2a189505976cc273d79cffaf6',
    'fantasy_r16_author_silver_crescent_moon_palace': 'a485644aaee328b0b094e7aca1fd5edf1ff9db3fd81fef0f718637453874357d',
    'fantasy_r16_author_staghorn_crown_monastery': 'e2ee470452618d81d89019df085ced7f1aeecca3be5f77189e7be2f961d450c4',
    'fantasy_r16_author_violet_geode_mountain_academy': 'dd34d294c6a682534947596f15a05dd83956597f766d508d772145f600be7969',
}
# Exact verified Quality62 canonical source tree1374fd73…, 30 changed author roots only.
AUTHOR_REV11_PINS={
    'fantasy_r16_author_amber_honeycomb_fortress': 'c02f4446481f5f777fbb43743d5cde930ebafb44b0cfa3c174576a05904120b0',
    'fantasy_r16_author_amethyst_rootshaft_mining_city': '0c57c67fcf0e16990a152d4a20626031e7d134bf176645a7accd94c89843f859',
    'fantasy_r16_author_black_opal_resonance_cathedral': 'c104664d82e75ab7b4c5c2c722595dd7af64a5b83d231211187bde223a523642',
    'fantasy_r16_author_blackamber_cliff_mausoleum': 'a26428a674b87d7edca2780a147a29f0e7bb63f48c85aad40a2d5e0ce7d7866c',
    'fantasy_r16_author_blackthorn_cathedral': '2dca82ea469516fe3d7cf9b2ba50ec9ef120e470674bcbde73a38eaff2204602',
    'fantasy_r16_author_cloudbarley_pass': 'befae80a16c8f3853c3c6583eae83c4dadc07d2d98af2bf889dc81d3cc69c13e',
    'fantasy_r16_author_cobalt_octopus_archive': 'd0cd5ea475e02e21c94c5931348f8bf19662d48b902630bddb2091d214e0c7dd',
    'fantasy_r16_author_cypress_nine_tier_pagoda': '994a7fcf67c3d90bab79f2500ae56f42dd48b9e509a0bf090ea43d34e945bede',
    'fantasy_r16_author_deepglass_mine_exchange': 'f6f0ed3e5a537276fbcaec28c1814b77dd248f58fcd1b69895e6e01281b7ef29',
    'fantasy_r16_author_duskglass_star_compass_citadel': 'ad5e186ffa4e71a73d173e37bfe376ae82b4464cedf0ae062ddfea192da219a5',
    'fantasy_r16_author_frostfall_terrace_abbey': 'a70a5fe9a814e21a3d9e91c15e8aff3b0dace923d35a11cad1c577e6561f4bda',
    'fantasy_r16_author_golden_scarab_tomb_city': '8457af68d2e73fd8d58314ab6a4dd9a6eb57a5bfd9f93bbe063162f1163030f5',
    'fantasy_r16_author_ivory_codex_hall': 'b05f630c069e55778dcdce1463aad31318760bc091cc17a0d89f4384f030e326',
    'fantasy_r16_author_ivory_elephant_palace': '1782fa6078d6e9536ea8060a6a99aeee02bafeac9d15385f3b4a8e50cec881bb',
    'fantasy_r16_author_jade_lotus_water_sanctuary': '7858af9a3f30a2138c943a828b6eb1eb72d706569702db535e0c6f9e5180f8b6',
    'fantasy_r16_author_moonrift_cliff_sanctuary': '7df36f09602d12954d6d5fec136ed1e71cd4a522c4e49cea22cbb7ad8824015f',
    'fantasy_r16_author_northwind_longship_mead_palace': '22cf51d27b48935e6b61e43f63d01d92547de8fb51775db4ce9f8fd29aae308a',
    'fantasy_r16_author_obsidian_spiral_archive': '518e99a2680efe517a4f77488036bd5cb86eb03cfe97b435c1d8d26f0f7989fd',
    'fantasy_r16_author_ochre_amphitheatre_forum': '9806aa43799ee32d1fbe65569f4bcc05372bdeef4109d9737d983705284ea677',
    'fantasy_r16_author_ochre_falcon_stair_sanctuary': '169f88a45afd719a868e92e6cb518d565082b18d8b9e29febb3bcfdfaec82cff',
    'fantasy_r16_author_orichalcum_orrery': '1c4d52aa365bcc2b6a9f3eaaeef249d5b649b3ec44bdfc13b2ecd270477a735e',
    'fantasy_r16_author_ravencrag_fortress': '0fd68bcef52d1e66790f04f1611f9018df80e8f2a3c7ff98fff27216f299e3cc',
    'fantasy_r16_author_rimepass_cliff_town': '54564f7ddb37b77e38ab1d3aed23f9f61290510eef1c1cf260a04429db5058d3',
    'fantasy_r16_author_saffron_windcatcher_palace': '68f339df3382e26f405dfce6f36982ed8031155a0452c5d20b139c329ba4b4e0',
    'fantasy_r16_author_serpentcoil_canal_citadel': '7e0226fbf06822b9e324548c234d5abb270cfa385305cebf4d2a3c577f1289ea',
    'fantasy_r16_author_silversong_lyric_house': '1bc92050d345f0708da7f56541eafd8f594b034b0c336b775bb10950896a550b',
    'fantasy_r16_author_sleeping_stone_warden': '7a4ae6dceb3b7c3fd1cba37c93217031d22e3959265ed98ceb5ee10487c72be9',
    'fantasy_r16_author_sunring_trials': '6b437d3002c4d526d350ff936a11930dd0a5eb394f102e20ae8025ae631f988b',
    'fantasy_r16_author_tidebreak_harbour': 'e7fd6cb04f8f5c4d914e054004a87f4d30afcc6dffbc91736c624c9ccf1bd701',
    'fantasy_r16_author_winters_crown_ice_palace': 'fd10ead457ba5f5fcc6012ed6a026136b8ce70562362434a0ce2ff67ecc0cf6b',
}
# Pass30 exact canonical25 changed authored roots only; independently reviewed finite lexical proofs.
AUTHOR_REV12_PINS={
    'fantasy_r16_author_amber_honeycomb_fortress': '2e325a65af7da736aecdfe92f058bcaac58133c32cfdc6db64a0f5fa964b4564',
    'fantasy_r16_author_aurewind_skyport': '79423a83110c2f019a0ecc8be36a3f1165f25df747b59ca7526bb08edecc1df3',
    'fantasy_r16_author_black_opal_resonance_cathedral': '409e6a661937b2456f3ee6dd5236cc2d067aa092a4dbba4d1c7040abb2f6acc9',
    'fantasy_r16_author_cloudbarley_pass': '1b1084f16454395f6c28458307f80efc1885dedab54f29353ffa529461281422',
    'fantasy_r16_author_cobalt_octopus_archive': '518091e1d27e17015dfae5ce7e1a3af7a0f211d1c7f9ab07ad9389fdbba33cab',
    'fantasy_r16_author_cypress_nine_tier_pagoda': 'bdb31dd1108d5dc2881108ed23f265bc1984ecf361918b17e10b0892dc596afd',
    'fantasy_r16_author_deepglass_mine_exchange': '0bee8654dda44015b2c867ee9b336d2cf09d7acff4080deb670646c5acee5377',
    'fantasy_r16_author_gilded_artificer_vault_labyrinth': 'f04cc533324d0a5173ee2a1a9adef5b4ef8157c97ab85a51b26dc52538c9e050',
    'fantasy_r16_author_gloamvault_undercity': '7826dc4a00bb3e3af48d09c8d688a6d3498d5b8dbc66ee6a97b62b87c7453315',
    'fantasy_r16_author_inkspire_arcane_academy': '42d4621dd8c0c25d53a23791a8797993ce98b8bd8bda5fabfd00e6bc5f5aa4a7',
    'fantasy_r16_author_moonrift_cliff_sanctuary': 'c37da1fe684278e28792f91bd47e0ac8ee701dd9cd3829f88cc4d475bd784655',
    'fantasy_r16_author_morrowveil_labyrinth_castle': '14c576fca0f53e5e206e95fa06c38a723e9c28fe9a462d00958afaed0e1baddc',
    'fantasy_r16_author_nimbus_hollow_flying_district': '7319d406a3fd321088f8cf65172d7f79532a226038b71b2dff40deae3ddeb64f',
    'fantasy_r16_author_obsidian_scorpion_bastion': '67def2363f8cf890db36197373be7088e702cd879752f0a61ce29c25c72fd9ca',
    'fantasy_r16_author_obsidian_spiral_archive': 'ad8c04774ed340dbc13896ccfa8daca2ac6cee4662329ee52540da85023f28df',
    'fantasy_r16_author_pearlward_sunken_observatory': 'b9b95f40e2a845fdfc4132936c16dc4234c62d920a3548dfce339ad6a3a26727',
    'fantasy_r16_author_prism_colossus': 'd79942daf2bd5376f83fa444042e3b656e3d44c774c0a30f80ee4068833c49b3',
    'fantasy_r16_author_ravencrag_fortress': '177d2d0d73b4a03f545a82dc2f0d0d423a749fd1a56ed04cc54d3c061e15bd51',
    'fantasy_r16_author_serpentcoil_canal_citadel': 'f92c34e4860c9e1e35e13caced3f8469440ba4495630ea5f0bb2a883f4af1bbb',
    'fantasy_r16_author_silversong_lyric_house': '94ed9dfcc35c23af9c256b6e5ccb3238d56fb0e13528047c741ab3a4f1f68bac',
    'fantasy_r16_author_sunring_trials': '9f7c428d13ffd31a1e1420a93d95e9d5ad03584647a4ac19189cd6d3372f8bab',
    'fantasy_r16_author_thornveil_courier_aerie': 'dc9828259d604dfa3a7a885ed3801369e41d75449de7820f16a0b1908d83a934',
    'fantasy_r16_author_tidebreak_harbour': '7ecc2f1339b155275f9b654424a1265ac63132b07e4b6e7c658feb175ae3a4d9',
    'fantasy_r16_author_winters_crown_ice_palace': '3897b3a9fd46e5b3efda96332e4c160e303686ff9af57f1c6f2decd1648001d7',
    'fantasy_r16_author_worldheart_suspended': '9b6bf1112e3c867e4b8f416b6152b5a3c63d530b82c945b455bf565099783833',
}
# Pass40 exact canonical35 author roots only; independently reviewed finite lexical proofs.
AUTHOR_REV13_PINS={
    'fantasy_r16_author_abyssal_lantern_exchange': '24077694775432a831f74c5bc30c51b185c00fc8c7a313a7b9c031fe2aaf802c',
    'fantasy_r16_author_amethyst_rootshaft_mining_city': '3fc4894427b6a19dad222ba7f92b23b0fd9b23cd45c8b8a954d241b035baf01a',
    'fantasy_r16_author_ammonite_fossil_university': 'f2823ef394817b3119fc736f20806816b1552facb1a5129b59a6a160e1f0e3e1',
    'fantasy_r16_author_ashwood_dragon_stave_church': '36f39cdcb14df289c641eab09f77c12e7d9283c8602aa987794d667ff07c57bd',
    'fantasy_r16_author_blackglass_dragon_gate': 'dc926bd44713fe9a56ec651ebff91e3396f46caeef25098ecdfbe196ce760134',
    'fantasy_r16_author_cinderwake_thermal_baths': '1ff9da608fe174681e9e4f3ff5e5a942d281c65411b21f4caf69a3c89508cbf5',
    'fantasy_r16_author_cloudseed_arboreal_repository': '2b444c4c2ad130f1b5f459ae11a63b7d962c49a13359d7a942163a057de3dba8',
    'fantasy_r16_author_copperleaf_royal_mint': 'fa381176e2caac49f8a4df6740559a25781bd169d99103672929ece238e7a2e8',
    'fantasy_r16_author_coral_starfish_harbor_guild': '3cf52460a667e8cdb971d19e2d6cb11c13935d5e71d5297f253203302e161a83',
    'fantasy_r16_author_dawnforge_anvil_guild': '1cef7917310a5aee51bbc6a44fbe1e8589b57080d3a6582fd34b44f3b14a538a',
    'fantasy_r16_author_dawnwater_capital': '41f3ba85989f9f8ffd647cd7da53f1f1a24daf25f5f57c13f9bb409aa5cd9c5c',
    'fantasy_r16_author_diksam_windglass_beacon': 'a167ddb095342989f941aba9ae42ceaf82198b85ad434384d059d03a357e735a',
    'fantasy_r16_author_duskpetal_lantern_district': '59a1e3af8c1d4e9fc394c94c127aa5e41484abd047faf8390c8c38bf16d41ae7',
    'fantasy_r16_author_eclipse_necropolis': 'b7306523c0041d04c97c613d43fad84355954278457448436d4a322240b90710',
    'fantasy_r16_author_fivefold_hand_sanctuary': 'bfbc12eb37a26293eca25b54bcad7701d610d134f745c6ea1a8c6b14a344667f',
    'fantasy_r16_author_gilded_heron_viaduct': 'f00a041c14651db5f82aafd3172e540013d035998b0d9d4d1e5941f09a88c237',
    'fantasy_r16_author_golden_scarab_tomb_city': '5f90b24836309efc887d353e22cb2ebb957c97c19d0910194d80747d319c108d',
    'fantasy_r16_author_gossamer_spire_silk_guild': 'f01e1af6b5f1a60f9464716969d0e23142593339fc4fe1934d665e6187937a7c',
    'fantasy_r16_author_heliodor_lantern_citadel': '33c72689be2468af7be6e412d5486d9ce965f0c54de63868107efe9136d1dfc4',
    'fantasy_r16_author_honeyveil_apiary': '4acb5181c0602f93207ae4763a40f2f66f19798afa7b8d5c97b1b96789d5f916',
    'fantasy_r16_author_ivory_elephant_palace': '899522f2b95229ef115dbd5a5a1ef82dd87e77af23a870a4cf66cb2944ab0b5f',
    'fantasy_r16_author_jade_lotus_water_sanctuary': '0245d54230b72ef5a71c27ec06935ce0766387dfd1f9e3c6ac359449d6bd4899',
    'fantasy_r16_author_marigold_archive_stepwell': '98deab544eb26b1377e56ee30c8c4dec703bfc06c612e791468a15f4e5306fca',
    'fantasy_r16_author_mariners_gable_canal_exchange': 'e6ed285f8ba439738f4a97309dcd16b7e83ef6ae0a5685e167d594bbe386aedc',
    'fantasy_r16_author_mistfen_stilt_hamlet': 'f3ccf783382df78a5aaf0818c67431f01cac650b4cac100b9ee7512458987ee3',
    'fantasy_r16_author_mossback_turtle_caravan_hall': '3997175734801bfa372528bdc4fa0d57e54129b988d88398d2ff271a9e5917af',
    'fantasy_r16_author_mycelial_alchemy_undercity': '0368f9a8b2c15de5ae6feb7f0041663f6b2bba86e9dc06d1c248fe882c061cc5',
    'fantasy_r16_author_northwind_longship_mead_palace': '20b1772650c597fdc26201e9ba8b1e6a77a47bccee85b466014bc0c0f0d4c5b4',
    'fantasy_r16_author_oathglass_tribunal': '02f3ad662d5aa9861506f2822df027bce97fe2d9f20bf1df47963e9a54e65bef',
    'fantasy_r16_author_red_desert_ruby_gate_bazaar': '2e0770bda305ec0429203898bcfcef56b56177e5829415a3506f62a52b3904a6',
    'fantasy_r16_author_saltglass_caravanserai': '62e486deb3c5d941dbb794d833b43f67388dc77c83ec30f82f96f64e093046f4',
    'fantasy_r16_author_seven_sluices_hydraulic_citadel': '367c8b9556ee3c4101d18de6de45dd9a7a41803b2e568316f358747d65e6419b',
    'fantasy_r16_author_silver_crescent_moon_palace': 'f6a06c3a9ec77798c126a28b6d9f6900151710f0cc7d8a08189912c218da6f29',
    'fantasy_r16_author_stormglass_observatory': '30226e3e3f914ae873662477a2c3a6a612a85fb0aa228e7d735dd88a10aa4409',
    'fantasy_r16_author_violet_geode_mountain_academy': 'ba55769fd06ede10ee50b100da4344af37a8ce3d4fe7a04eded1968da34d4f5a',
}
# Exact Pass50 canonical37 revised author roots only; independently reviewed finite lexical proofs.
AUTHOR_REV14_PINS={
    'fantasy_r16_author_amber_honeycomb_fortress': 'b2766c088aeb1604d3465295a61dd05fa419594207bbf92756340d413b65ef16',
    'fantasy_r16_author_amber_seven_gate_labyrinth': '92485b287b08d43221d4ae70acf2cce5bf8a53200e6ad466fb5bc6dbcbc85f9c',
    'fantasy_r16_author_ashenbell_foundry': 'e1a48c713a01fcfd9590cd527eed4b0e6045090a3b4a3eea41feb748d2e4a1b6',
    'fantasy_r16_author_astral_sky_citadel': '8a7837939ffb23891f9abfa58f82c1ede07705ee3c9b44b0aace8e448767583a',
    'fantasy_r16_author_aurelia_hanging_cliff_city': '952b66251f0dd938cb825cd6917f09f1dc4e9fca989d3da88849a7b247d17930',
    'fantasy_r16_author_bamboo_rainleaf_tea_academy': 'eb22a3d7327401c504517d482b3abb97c0cafc4e3ce8fda9bc216aa8594e55bc',
    'fantasy_r16_author_blackrose_lantern_city': '8512a393f11166ab59fece65acf57ade8b5769d66901ffac97ccd0809e884877',
    'fantasy_r16_author_blackthorn_cathedral': '4c090400c16e44336b8304957a600113f50e1bf4a16614fbc214f9f69e66fca3',
    'fantasy_r16_author_celadon_rice_shrine_village': '969e6c590f791aae0273bb5f24a49641dcccd959da1f13a2fc08fdaa118dc306',
    'fantasy_r16_author_cloudseed_arboreal_repository': 'da35e6724445b8ca759ae52592abfb264919d6454020f17a75dbf91fbdb547c4',
    'fantasy_r16_author_coralwake_tidal_archive': '649883be8c81d66d56339bd70165538766373d7281342f0a24f5729ba33e473c',
    'fantasy_r16_author_crown_of_asteria': 'ac7f9e6cf4b3de00554701b29d3803258a4f9d929ad9cd9f985888ed2626e370',
    'fantasy_r16_author_duskglass_star_compass_citadel': 'c6a53e5c3c44017b64ddb1d86693935109daecdb45b193553575bc578df7fa2a',
    'fantasy_r16_author_emberwadi_cliff_city': 'd4f56310709de220f0aec4c2e49459fbb8939b4555541ecfc9ddc4f3c0067649',
    'fantasy_r16_author_everbloom_city': '06faf7c87e730ab4b1b1447ae3fd2608275c93fd33080262755728ffcaebd858',
    'fantasy_r16_author_frostclock_guild_market': 'be2d221bc602a3b58194ff36d08720e6b910b8ed75df06b2a5449d30d3465dba',
    'fantasy_r16_author_frostfall_terrace_abbey': '92256d2bb4603e1d8b6b6403f4fafe23e07fa4a7d3b74e4777c561108c0d569b',
    'fantasy_r16_author_golden_phoenix_ascension_citadel': '58cfd445729f1ded1bb26ff0d2cad5982c3889522565c6b980880cadb1d14e50',
    'fantasy_r16_author_hearthroot_feast_hall': '5d91ca8e59634fbd6268dde28a36a917793df716f7990f3894840937c1233af7',
    'fantasy_r16_author_hollow_star_abyss': '824982a78b450c770f3e1eb606eabeed970f3ff5007506abeb3ca1f7f1eee5bd',
    'fantasy_r16_author_ivory_ninefold_bridge_city': 'c6ae5a764dc62b436192ed21dfc11a55fa014b0b81a27ad2addb8329d105b619',
    'fantasy_r16_author_jade_rain_pyramid_city': 'd56d23dca41058e9881c180f8bd325004dc0ca6ce17eb058b462b492a4264f28',
    'fantasy_r16_author_marblewake_quarry': '0d49d4856ccff8c4c4320976d033356e7d1387dfc13852e41395ce24e53a6c4b',
    'fantasy_r16_author_obsidian_spiral_archive': '67a5a804da91b7b074ea5945711c9ed014227e9cebaf036eb51063f9f9d0d1da',
    'fantasy_r16_author_pine_barrens_sawyer_guild': 'fb860ba946783d3c9a2e8465014be71e57a4b701f09a3256b6e8552f130a9700',
    'fantasy_r16_author_runebound_liftworks': '48df3d872ff9d61b8d01070c7a9b1860d682ac81832ebfb801af6616f6738c23',
    'fantasy_r16_author_sablefire_caldera_fortress': '32d8a569c766511f3049b433ec0384958ed36adc37405e84383accba3067c7f6',
    'fantasy_r16_author_saffron_windcatcher_palace': '06ee0a432be6fb0bd8aafec35763a0c771028fae43c29b58f52013c8d5867738',
    'fantasy_r16_author_serpentcoil_canal_citadel': '53eeed291f800292c93a8dec3fa39811718f85a7e32a6f13ef3795d65dabc452',
    'fantasy_r16_author_silver_birch_seven_cupola_monastery': '3058e911db6b26960d36e114f9d1f82227b7526452c9dcc69adb6e3160c66cf7',
    'fantasy_r16_author_staghorn_crown_monastery': '80d0e4ac30a7c9d1fde45e32495cfcecb18a388438da132293289e351bffc1bb',
    'fantasy_r16_author_starling_bellflower_hospice': '0a91119a7849e76f92549ccb6040eefc5ed9e261c3f87241c4867ccea3e05b64',
    'fantasy_r16_author_steppe_falcon_caravan_belfry': '85dd2a011fdb388db090b4740ca47a1467c46334d7f886eeee3729f52550546e',
    'fantasy_r16_author_thistlewick_crooked_apothecary': 'd5a4d3ecbd31e34d876ee781531e16879cbda1c44b45ffe100e9b09b890d294c',
    'fantasy_r16_author_umbral_choir_labyrinth': 'bb131e68f8f1075cf119b210bc6ade0cd92dcb635d8005ddd91ac46eb3705e85',
    'fantasy_r16_author_vesper_loom_archive': '2a0621d133242c3cfee254955b675f0483f77e65e21e7659a53329493b2ca763',
    'fantasy_r16_author_winters_crown_ice_palace': '95f20a8c8860ded604a906f6baa5e69cc919dba532f3a38beff5f8ddd666150e',
}
# Keep offsets identical when masking comments and all string/SNBT literals.
MASK=re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*')
TOKEN=re.compile(r'\bfor\b|\bwhile\b|\b(?:getBlock|block|structure|structureAt)\s*\(|[{}]')
LOOP=re.compile(r'for\s*\(\s*num\s+([A-Za-z_]\w*)\s*=\s*(-?\d+)\s*;\s*\1\s*<=\s*(-?\d+)\s*;\s*\1\s*=\s*\1\s*\+\s*(\d+)\s*\)\s*\{')
CALL=re.compile(r'(getBlock|block)\s*\(\s*([^,()]+),\s*([^,()]+),\s*([^,()]+?)\s*(?:,|\))')
class ProofError(ValueError):pass

def interval(expr,domains):
    def visit(n):
        if isinstance(n,ast.Constant) and type(n.value) is int:return (n.value,n.value)
        if isinstance(n,ast.Name) and n.id in domains:return domains[n.id]
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub):
            a,b=visit(n.operand);return -b,-a
        if isinstance(n,ast.BinOp) and isinstance(n.op,(ast.Add,ast.Sub)):
            a,b=visit(n.left);c,d=visit(n.right)
            return (a+c,b+d) if isinstance(n.op,ast.Add) else (a-d,b-c)
        raise ProofError('unsupported exact guard coordinate '+expr)
    return visit(ast.parse(expr.strip(),mode='eval').body)

def analyze(data,sid):
    digest=hashlib.sha256(data).hexdigest()
    if digest not in (PINS.get(sid),LOOT_PINS.get(sid),ART_VARIANT_PINS.get(sid),INITIAL_AUTHOR_PINS.get(sid),AUTHOR_REV2_PINS.get(sid),AUTHOR_REV3_PINS.get(sid),AUTHOR_REV4_PINS.get(sid),AUTHOR_REV5_PINS.get(sid),AUTHOR_REV6_PINS.get(sid),AUTHOR_REV7_PINS.get(sid),AUTHOR_REV8_PINS.get(sid),AUTHOR_REV9_PINS.get(sid),AUTHOR_REV10_PINS.get(sid),AUTHOR_REV11_PINS.get(sid),AUTHOR_REV12_PINS.get(sid),AUTHOR_REV13_PINS.get(sid),AUTHOR_REV14_PINS.get(sid)):return None
    raw=data.decode('utf-8')
    text=MASK.sub(lambda m:' '*len(m[0]),raw)
    # Leviathan's exact only externally carried coordinate variable is
    # initialized to zero and assigned the enumerated trial 0,4,...,16.
    domains={'lift':(0,16)} if sid=='fantasy_leviathan_cage' else {}
    if domains:
        assert raw.count('num lift=0;')==raw.count('lift=trial;')==1
    # The exact scripts must not mutate iteration variables outside their
    # finite for headers. The sole carried lift has the exact pinned assignment
    # above and is bounded by the enumerated trial loop.
    headers=list(LOOP.finditer(text))
    names={m.group(1) for m in headers}
    without_headers=LOOP.sub(lambda m:' '*len(m[0]),text)
    for name in names:
        if re.search(r'\b'+re.escape(name)+r'\s*=(?!=)',without_headers):
            raise ProofError('loop variable modified outside finite header: '+name)
    stack=[];multiplier=1;offset=0
    bounds={'block':None,'getBlock':None};counts={'block':0,'getBlock':0}
    while m:=TOKEN.search(text,offset):
        word=m[0].strip();offset=m.end()
        if word=='for':
            loop=LOOP.match(text,m.start())
            if loop is None:raise ProofError('nonconstant loop at '+str(m.start()))
            name,lo,hi,step=loop.groups();lo,hi,step=int(lo),int(hi),int(step)
            if name in domains or not (-256<=lo<=hi<=256 and 1<=step<=256):raise ProofError('invalid loop domain')
            n=(hi-lo)//step+1
            domains[name]=(lo,lo+(n-1)*step)
            stack.append((name,multiplier));multiplier*=n;offset=loop.end()
        elif word=='{':stack.append(None)
        elif word=='}':
            if not stack:raise ProofError('unbalanced source braces')
            frame=stack.pop()
            if frame is not None:name,multiplier=frame;del domains[name]
        elif word.startswith(('getBlock','block')):
            call=CALL.match(text,m.start())
            if call is None:raise ProofError('invalid exact guard call at '+str(m.start()))
            kind,*args=call.groups();box=[interval(expr,domains) for expr in args]
            counts[kind]+=multiplier
            old=bounds[kind]
            bounds[kind]=box if old is None else [(min(a,c),max(b,d)) for (a,b),(c,d) in zip(old,box)]
        else:raise ProofError('unsupported control/structure call '+word)
    if stack or any(v is None for v in bounds.values()):raise ProofError('unbalanced/empty exact guard')
    return bounds,counts

def profile(data,sid,generator):
    try:r=analyze(data,sid)
    except (ProofError,SyntaxError,AssertionError) as e:raise generator.AnalysisError(str(e)) from e
    if r is None:return None
    b,c=r
    writes=c['block'];reads=c['getBlock']+writes
    if max(writes,reads)>generator.MAX_OPERATIONS:raise generator.AnalysisError('exact guarded flagship operation cap exceeded')
    w=b['block'];r=[(min(a,c),max(b,d)) for (a,b),(c,d) in zip(w,b['getBlock'])]
    def shape(box):return generator.Bounds(*(generator.Interval(a,b) for a,b in box))
    return generator.Profile(sid,shape(w),shape(r),writes,reads,0,{sid},
        f'{generator.PACK_SOURCE}; Terra 016961c19; exact guarded flagship lexical finite loops sha256={hashlib.sha256(data).hexdigest()}; all branches and forced-write reads counted')
