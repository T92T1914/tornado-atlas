# Bridge Creek and Moore, May 3, 1999: the center line of Figure 8

Recorded on December 26, 2026. Figure 8 of Speheger, Doswell and Stumpf
(2002) draws a dashed line that its legend calls "Convergent Center Line of
Tornado". This record holds 107 positions of that line, read from the page
images in the PDF, and compares them with the midline that the
[survey anchor package](../docs/bridge-creek-moore-survey-anchors.md)
computes from the NWS damage outline. At those positions the drawn line lies
between 159 m left and 202 m right of the midline, seen in the direction of
travel. Of the 107, 49 lie within 60 m of it, which is as close as two panels
of the figure agree with each other. The line carries no time. The comparison
moves no pin.

## The images

The PDF is the copy listed in the
[anchor record](bridge-creek-moore-anchors-2026-12-15.md). Figure 8 is one
image on each of three pages, with two panels in each image. The second and
the third panel were read earlier for their Bridge Creek label, in the
[figure record](bridge-creek-moore-figures-2026-12-23.md). All six are read
here, and together they cover the whole path.

| Panels | Page | Object in the PDF | Image | Bytes | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| First and Second | 374 | 133 | One bit for each pixel in a fax coding, 3,200 by 4,801 px | 410,165 | `a3accec664d43007a1ab32b93ad0dc573b07ac5a9c74ecc7f4e9fe5c376996c6` |
| Third and Fourth | 375 | 135 | One bit for each pixel in a fax coding, 3,116 by 4,826 px | 1,321,823 | `eef079f47d09e127d2189852152354677c9aca08f4228fa4e9d953dabfb0999a` |
| Fifth and Sixth | 376 | 137 | One bit for each pixel in a fax coding, 3,100 by 4,826 px | 1,609,870 | `7c9c0aff95aeb2933f1f689723093c2c99117a7bc92d34ed19a7bad5d92d5f0c` |

The repository keeps none of the images, because no rights record allows it.
The reading can be repeated only with that copy of the PDF.

## How a panel is placed on the ground

Each panel draws roads. Where two roads cross in a panel, and the road files
of the 2010 TIGER/Line Shapefiles have the same crossing, the pair ties a
pixel to a longitude and a latitude. The pixel position is the middle of both
drawn roads, found from the count of dark pixels across each of them. The
panel is then laid on the plane of the build with one scale, one turn and one
shift, chosen so that the squares of the distances left at the crossings add
up to the least. Two crossings lay more than 8 px from a first fit and were
left out. One is in the fourth panel, about 52 m off, and one in the fifth,
about 45 m off.

The files of McClain, Cleveland and Oklahoma County are the ones the
[reference line record](bridge-creek-moore-reference-lines-2026-12-23.md)
lists. The file of Grady County is
`ROADS/tl_2010_40051_roads.zip` under the address given there, 2,122,361
bytes, SHA-256
`a05a98b27308e779f14285ba78fdff3b1c916d53cb03c3f97b452fdffd1e8aaa`, fetched on
December 23, 2026.

### The road crossings

Positions are in pixels of the page image, with x to the right and y down.
The names are those of the road files, one or two for each crossing.

| Panel | Roads | x | y | Longitude W | Latitude N |
| --- | --- | --- | --- | --- | --- |
| First | E1270 Rd, N2940 Rd | 2776.2 | 609.1 | 97.758743 | 35.174737 |
| First | E1280 Rd, N2880 Rd | 746.2 | 946.1 | 97.864634 | 35.160231 |
| First | E1280 Rd, N2900 Rd | 1427.6 | 947.1 | 97.829205 | 35.160224 |
| First | E1290 Rd, N2900 Rd | 1423.7 | 1281.5 | 97.829264 | 35.145709 |
| First | E1280 Rd, Creek 1280 | 1597.8 | 947.0 | 97.820311 | 35.160226 |
| First | E1280 Rd, N2890 Rd | 1090.0 | 947.0 | 97.846846 | 35.160229 |
| Second | E1240 Rd, N2970 Rd | 2631.0 | 2732.0 | 97.706174 | 35.218265 |
| Second | E1270 Rd, N2940 Rd | 1627.6 | 3746.8 | 97.758743 | 35.174737 |
| Second | E1280 Rd, N2900 Rd | 281.4 | 4092.8 | 97.829205 | 35.160224 |
| Second | E1260 Rd, N2970 Rd | 2640.1 | 3407.2 | 97.705872 | 35.189373 |
| Second | E1290 Rd, N2900 Rd | 279.4 | 4428.6 | 97.829264 | 35.145709 |
| Second | E1280 Rd, Creek 1280 | 450.9 | 4092.4 | 97.820311 | 35.160226 |
| Third | E1200 Rd, NW 16th St | 1553.8 | 663.3 | 97.671061 | 35.261922 |
| Third | E1240 Rd, N2970 Rd | 881.4 | 1683.8 | 97.706174 | 35.218265 |
| Third | E1240 Rd, Morgan Rd | 1216.7 | 1683.6 | 97.688551 | 35.218261 |
| Third | E1230 Rd, N2990 Rd | 1552.9 | 1340.2 | 97.670888 | 35.232842 |
| Third | E1200 Rd, N2970 Rd | 879.1 | 664.1 | 97.706202 | 35.261882 |
| Third | E1220 Rd, N2980 Rd | 1217.7 | 1007.5 | 97.688579 | 35.247313 |
| Third | Sooner Rd, Czech Hall Rd | 204.4 | 1345.0 | 97.741611 | 35.232786 |
| Third | NW 16th St, N Council Rd | 1890.2 | 665.1 | 97.653213 | 35.261901 |
| Third | N Country Club Rd | 2562.8 | 320.6 | 97.617853 | 35.276646 |
| Third | NW 16th St, N Country Club Rd | 2566.6 | 658.5 | 97.617835 | 35.261914 |
| Third | 340th St, Sandrock Rd | 2231.9 | 2019.3 | 97.635664 | 35.203816 |
| Third | 350th St, N Rockwell Ave | 2230.7 | 1679.8 | 97.635503 | 35.218309 |
| Third | 350th St, S Meridian Ave | 2903.1 | 1676.3 | 97.599914 | 35.218377 |
| Third | S Country Club Rd | 2569.4 | 1338.1 | 97.617840 | 35.233062 |
| Fourth | SW 179th St, S Pennsylvania Ave | 2950.5 | 3646.4 | 97.547236 | 35.290785 |
| Fourth | W Rock Creek Rd, 72nd Ave NW | 2954.5 | 4655.6 | 97.547240 | 35.247373 |
| Fourth | SW 149th St, S May Ave | 2608.0 | 2971.7 | 97.565254 | 35.319556 |
| Fourth | E1200 Rd, NW 16th St | 599.2 | 4320.1 | 97.671061 | 35.261922 |
| Fourth | E1220 Rd, N2980 Rd | 263.7 | 4663.0 | 97.688579 | 35.247313 |
| Fourth | N2990 Rd | 597.5 | 3978.4 | 97.670840 | 35.276521 |
| Fourth | NW 16th St, N Country Club Rd | 1612.1 | 4315.6 | 97.617835 | 35.261914 |
| Fourth | NE 16th St, N Portland Ave | 2286.3 | 4314.3 | 97.582457 | 35.261933 |
| Fifth | NE 27th St | 2904.9 | 403.9 | 97.459487 | 35.363108 |
| Fifth | NE 27th St, Cedar Ln | 2467.1 | 394.0 | 97.482284 | 35.363274 |
| Fifth | W Indian Hills Rd, S Santa Fe Ave | 1894.3 | 2093.5 | 97.512051 | 35.290761 |
| Fifth | SW 179th St, S Pennsylvania Ave | 1230.2 | 2088.5 | 97.547236 | 35.290785 |
| Fifth | W Indian Hills Rd, S Bryant Ave | 2912.6 | 2095.9 | 97.459105 | 35.290832 |
| Fifth | W Indian Hills Rd, 36th Ave NW | 2231.6 | 2094.2 | 97.494390 | 35.290785 |
| Fifth | W Indian Hills Rd, S Western Ave | 1560.9 | 2090.3 | 97.529736 | 35.290723 |
| Fifth | SW 149th St, S May Ave | 887.2 | 1412.6 | 97.565254 | 35.319556 |
| Fifth | SW 104th St, S May Ave | 883.9 | 401.0 | 97.565449 | 35.363120 |
| Sixth | SE 89th St, S Shields Blvd | 152.6 | 4644.1 | 97.503515 | 35.377241 |
| Sixth | I- 240, S Midwest Blvd | 2351.1 | 4388.9 | 97.388344 | 35.388588 |
| Sixth | SE 40th St, East Ave | 827.6 | 3554.7 | 97.468074 | 35.424402 |
| Sixth | SE 59th St, S Air Depot Blvd | 2010.8 | 3971.3 | 97.406004 | 35.406315 |
| Sixth | SE 44th St, S Bryant Ave | 999.0 | 3639.7 | 97.459196 | 35.420810 |
| Sixth | SE 59th St, S Sunnylane Rd | 1340.3 | 3972.4 | 97.441291 | 35.406276 |
| Sixth | SE 59th St, S Sooner Rd | 1677.5 | 3970.5 | 97.423613 | 35.406272 |

### What each panel gives

The turn is counterclockwise. The two distances are those left at the
crossings after the fit, as the root of the mean square and as the largest.
The last three columns count the positions of the next section.

| Panel | Crossings | m per px | Turn, degrees | Distance left, m | Largest, m | Positions | Along the midline, km | Left of the midline, m |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| First | 6 | 4.751 | +0.07 | 10 | 19 | 9 | 9.44 to 13.49 | +65 to +159 |
| Second | 6 | 4.754 | -0.12 | 9 | 14 | 14 | 9.63 to 16.05 | -4 to +145 |
| Third | 14 | 4.764 | -0.09 | 16 | 33 | 21 | 19.00 to 31.38 | -198 to +158 |
| Fourth | 8 | 4.775 | -0.15 | 16 | 21 | 29 | 22.44 to 38.62 | -202 to +151 |
| Fifth | 9 | 4.757 | +0.14 | 23 | 37 | 17 | 32.12 to 48.48 | -144 to -10 |
| Sixth | 7 | 4.772 | +0.06 | 16 | 20 | 17 | 47.95 to 59.47 | -123 to +25 |

## The center line

The dashes are about 14 px long and repeat every 28 to 31 px, about 140 m on
the ground. A program found the dark runs of that length up to about 450 m
from the midline. Near each half kilometer of a panel one of them was picked,
no more than 160 m from the mark, and looked at in an enlarged part of the
image. The 24 picks that touch a contour, a road, a label or its pointer, or
that may be no dash, were left out. The position is the middle of the dash.
Four positions of the sixth panel, at 50.06, 52.54, 59.10 and 59.47 km, were
read by eye from a part enlarged three times.

### The positions

The distance along the midline is that of the midline point nearest to the
position. A positive number in the last column is a position left of the
midline, seen in the direction of travel, and a negative number is one to the
right.

| Panel | x | y | Longitude W | Latitude N | Along the midline, km | Left of the midline, m |
| --- | --- | --- | --- | --- | --- | --- |
| First | 1733.0 | 459.2 | 97.8132 | 35.1811 | 9.44 | +65 |
| First | 1812.5 | 385.9 | 97.8091 | 35.1842 | 9.94 | +159 |
| First | 1931.4 | 319.8 | 97.8029 | 35.1871 | 10.59 | +144 |
| First | 2005.9 | 281.1 | 97.7990 | 35.1887 | 10.99 | +121 |
| First | 2103.8 | 222.7 | 97.7939 | 35.1912 | 11.53 | +125 |
| First | 2202.6 | 173.5 | 97.7887 | 35.1934 | 12.05 | +97 |
| First | 2275.8 | 136.4 | 97.7849 | 35.1949 | 12.44 | +94 |
| First | 2372.0 | 81.2 | 97.7799 | 35.1973 | 12.96 | +119 |
| First | 2468.8 | 26.9 | 97.7748 | 35.1996 | 13.49 | +132 |
| Second | 612.1 | 3573.3 | 97.8118 | 35.1824 | 9.63 | +117 |
| Second | 661.4 | 3537.4 | 97.8092 | 35.1839 | 9.91 | +137 |
| Second | 758.3 | 3478.1 | 97.8042 | 35.1865 | 10.45 | +145 |
| Second | 856.2 | 3428.4 | 97.7990 | 35.1886 | 10.97 | +109 |
| Second | 947.0 | 3375.3 | 97.7943 | 35.1908 | 11.47 | +107 |
| Second | 1061.3 | 3311.4 | 97.7883 | 35.1936 | 12.09 | +102 |
| Second | 1130.8 | 3272.2 | 97.7847 | 35.1952 | 12.47 | +115 |
| Second | 1228.2 | 3226.2 | 97.7796 | 35.1972 | 12.98 | +96 |
| Second | 1325.9 | 3171.0 | 97.7745 | 35.1996 | 13.52 | +109 |
| Second | 1423.1 | 3122.1 | 97.7694 | 35.2016 | 14.03 | +91 |
| Second | 1523.4 | 3075.2 | 97.7641 | 35.2037 | 14.56 | +58 |
| Second | 1602.3 | 3040.7 | 97.7600 | 35.2051 | 14.97 | +12 |
| Second | 1698.3 | 2986.5 | 97.7550 | 35.2074 | 15.49 | -4 |
| Second | 1797.6 | 2922.5 | 97.7498 | 35.2102 | 16.05 | +12 |
| Third | 568.8 | 1537.1 | 97.7225 | 35.2245 | 19.00 | -28 |
| Third | 666.0 | 1478.8 | 97.7174 | 35.2270 | 19.54 | -60 |
| Third | 809.4 | 1374.0 | 97.7099 | 35.2315 | 20.39 | -16 |
| Third | 907.1 | 1299.9 | 97.7048 | 35.2347 | 20.97 | +1 |
| Third | 980.6 | 1233.2 | 97.7009 | 35.2375 | 21.44 | +47 |
| Third | 1067.8 | 1143.7 | 97.6964 | 35.2414 | 22.04 | +104 |
| Third | 1138.7 | 1078.4 | 97.6926 | 35.2442 | 22.49 | +109 |
| Third | 1360.0 | 978.3 | 97.6810 | 35.2485 | 23.63 | -86 |
| Third | 1439.5 | 954.7 | 97.6769 | 35.2495 | 24.02 | -177 |
| Third | 1517.4 | 919.8 | 97.6728 | 35.2510 | 24.44 | -198 |
| Third | 1616.2 | 834.8 | 97.6676 | 35.2546 | 25.04 | -22 |
| Third | 1687.5 | 800.0 | 97.6639 | 35.2561 | 25.41 | +11 |
| Third | 1790.2 | 759.4 | 97.6585 | 35.2578 | 25.94 | +37 |
| Third | 1914.2 | 709.9 | 97.6520 | 35.2600 | 26.57 | +95 |
| Third | 1989.5 | 694.3 | 97.6480 | 35.2606 | 26.94 | +63 |
| Third | 2096.5 | 674.2 | 97.6424 | 35.2615 | 27.45 | +7 |
| Third | 2284.1 | 551.3 | 97.6326 | 35.2667 | 28.55 | +142 |
| Third | 2354.5 | 493.4 | 97.6289 | 35.2692 | 28.99 | +158 |
| Third | 2451.6 | 441.8 | 97.6238 | 35.2714 | 29.50 | +57 |
| Third | 2689.7 | 251.3 | 97.6113 | 35.2796 | 30.96 | +16 |
| Third | 2765.5 | 203.8 | 97.6074 | 35.2816 | 31.38 | -12 |
| Fourth | 177.9 | 4742.5 | 97.6931 | 35.2438 | 22.44 | +100 |
| Fourth | 253.0 | 4675.6 | 97.6891 | 35.2467 | 22.90 | +145 |
| Fourth | 400.5 | 4629.0 | 97.6814 | 35.2486 | 23.61 | -54 |
| Fourth | 481.1 | 4608.9 | 97.6771 | 35.2495 | 24.00 | -163 |
| Fourth | 563.6 | 4575.7 | 97.6728 | 35.2509 | 24.43 | -202 |
| Fourth | 658.2 | 4495.1 | 97.6678 | 35.2544 | 25.01 | -39 |
| Fourth | 759.3 | 4448.9 | 97.6625 | 35.2564 | 25.54 | -4 |
| Fourth | 857.3 | 4409.3 | 97.6574 | 35.2581 | 26.04 | +30 |
| Fourth | 959.0 | 4374.5 | 97.6520 | 35.2595 | 26.56 | +51 |
| Fourth | 1034.8 | 4353.2 | 97.6480 | 35.2604 | 26.93 | +44 |
| Fourth | 1163.1 | 4328.9 | 97.6413 | 35.2615 | 27.55 | -26 |
| Fourth | 1327.8 | 4210.1 | 97.6326 | 35.2666 | 28.53 | +129 |
| Fourth | 1397.2 | 4151.4 | 97.6290 | 35.2691 | 28.97 | +151 |
| Fourth | 1494.1 | 4102.3 | 97.6239 | 35.2712 | 29.48 | +41 |
| Fourth | 1680.9 | 3950.5 | 97.6141 | 35.2777 | 30.63 | +5 |
| Fourth | 1754.8 | 3901.2 | 97.6102 | 35.2798 | 31.05 | -27 |
| Fourth | 1995.8 | 3748.5 | 97.5975 | 35.2864 | 32.42 | -43 |
| Fourth | 2114.5 | 3684.9 | 97.5913 | 35.2891 | 33.06 | -87 |
| Fourth | 2192.4 | 3607.2 | 97.5872 | 35.2924 | 33.56 | -65 |
| Fourth | 2255.7 | 3539.8 | 97.5838 | 35.2953 | 34.02 | -48 |
| Fourth | 2348.9 | 3471.9 | 97.5789 | 35.2982 | 34.55 | -132 |
| Fourth | 2408.5 | 3392.8 | 97.5758 | 35.3016 | 35.02 | -92 |
| Fourth | 2443.8 | 3292.8 | 97.5739 | 35.3059 | 35.50 | 0 |
| Fourth | 2477.9 | 3218.3 | 97.5721 | 35.3091 | 35.89 | -44 |
| Fourth | 2494.1 | 3075.4 | 97.5713 | 35.3153 | 36.57 | +5 |
| Fourth | 2552.2 | 3010.3 | 97.5682 | 35.3181 | 36.99 | -29 |
| Fourth | 2626.9 | 2942.3 | 97.5643 | 35.3210 | 37.48 | -69 |
| Fourth | 2715.3 | 2866.8 | 97.5596 | 35.3242 | 38.04 | -29 |
| Fourth | 2789.8 | 2770.2 | 97.5557 | 35.3284 | 38.62 | -40 |
| Fifth | 211.4 | 2226.3 | 97.6002 | 35.2848 | 32.12 | -69 |
| Fifth | 262.2 | 2195.0 | 97.5976 | 35.2861 | 32.40 | -63 |
| Fifth | 362.5 | 2137.1 | 97.5924 | 35.2886 | 32.95 | -79 |
| Fifth | 522.4 | 1982.4 | 97.5840 | 35.2953 | 34.00 | -44 |
| Fifth | 619.2 | 1917.5 | 97.5790 | 35.2980 | 34.53 | -144 |
| Fifth | 717.2 | 1745.7 | 97.5739 | 35.3054 | 35.45 | -26 |
| Fifth | 766.6 | 1628.9 | 97.5713 | 35.3104 | 36.05 | -78 |
| Fifth | 767.9 | 1523.3 | 97.5712 | 35.3150 | 36.54 | -10 |
| Fifth | 828.0 | 1453.4 | 97.5681 | 35.3180 | 36.99 | -45 |
| Fifth | 913.0 | 1379.4 | 97.5637 | 35.3211 | 37.54 | -91 |
| Fifth | 982.9 | 1323.5 | 97.5600 | 35.3235 | 37.96 | -58 |
| Fifth | 2402.2 | 397.2 | 97.4859 | 35.3634 | 46.09 | -76 |
| Fifth | 2473.8 | 348.5 | 97.4822 | 35.3655 | 46.50 | -63 |
| Fifth | 2571.7 | 276.2 | 97.4771 | 35.3686 | 47.08 | -42 |
| Fifth | 2647.6 | 213.4 | 97.4731 | 35.3713 | 47.54 | -20 |
| Fifth | 2718.7 | 153.5 | 97.4694 | 35.3739 | 47.98 | -37 |
| Fifth | 2796.0 | 81.9 | 97.4654 | 35.3770 | 48.48 | -40 |
| Sixth | 805.4 | 4737.5 | 97.4693 | 35.3734 | 47.95 | -83 |
| Sixth | 886.6 | 4665.9 | 97.4650 | 35.3765 | 48.47 | -99 |
| Sixth | 958.7 | 4593.3 | 97.4613 | 35.3796 | 48.94 | -108 |
| Sixth | 1014.7 | 4495.7 | 97.4583 | 35.3838 | 49.47 | -50 |
| Sixth | 1089.1 | 4398.9 | 97.4544 | 35.3880 | 50.06 | -100 |
| Sixth | 1132.7 | 4349.1 | 97.4521 | 35.3901 | 50.38 | -95 |
| Sixth | 1219.9 | 4249.1 | 97.4476 | 35.3944 | 51.01 | -100 |
| Sixth | 1282.7 | 4177.1 | 97.4443 | 35.3975 | 51.46 | -123 |
| Sixth | 1329.1 | 4105.1 | 97.4418 | 35.4006 | 51.87 | -86 |
| Sixth | 1400.4 | 3981.8 | 97.4381 | 35.4059 | 52.54 | -40 |
| Sixth | 1450.5 | 3911.5 | 97.4355 | 35.4090 | 52.95 | -90 |
| Sixth | 1573.9 | 3694.2 | 97.4290 | 35.4183 | 54.14 | -73 |
| Sixth | 1598.5 | 3619.8 | 97.4277 | 35.4215 | 54.51 | -42 |
| Sixth | 1721.9 | 3319.3 | 97.4213 | 35.4344 | 56.05 | -115 |
| Sixth | 1729.6 | 3201.9 | 97.4209 | 35.4395 | 56.60 | -50 |
| Sixth | 1797.6 | 2683.5 | 97.4173 | 35.4618 | 59.10 | -29 |
| Sixth | 1794.1 | 2605.4 | 97.4175 | 35.4652 | 59.47 | +25 |

`tests/test_bridge_creek_moore_center_line.py` reads the tables of this record
and computes the offsets again from the pixel positions and the crossings.

### How good a position is

Neighboring panels show some of the same ground, so a dash there is read
twice, from two drawings with two fits. In 26 cases a position of one panel
has a position of the next panel within 60 m along the midline. The two
offsets of such a pair differ by up to 59 m. The largest difference is
between the fifth and the sixth panel at 48.5 km. Those two panels share two
pairs, and both differ the same way, by 46 and 59 m, as they would if a whole
panel were shifted. An offset of less than about 60 m does not show that the
two lines differ. The 60 m is the agreement of neighboring panels, which are
fitted to the same road files. It is no measure of the survey, and the paper
does not say how the center line was drawn or how exact it is.

### What the comparison shows

No dash was found before 9.44 km. The first panel shades most of that stretch
as F0/F1 and F2. From 9.44 to 16.05 km the center line runs left of the
midline at 22 of 23 positions, 19 of them by more than 60 m, and by up to
159 m.

Between 22 and 29 km it swings across the midline. It lies 145 m to the left
at 22.90 km, 202 m to the right at 24.43 km and 158 m to the left at
28.99 km. The third and the fourth panel both show this, and at 24.4 km they
differ by 4 m. The damage outline is 1.1 to 1.4 km wide in the stretch of row
2, which ends at 24.72 km.

Beyond 32 km it runs right of the midline at 44 of 47 positions, 24 of them by
more than 60 m, and by up to 144 m.

Six more stretches longer than 1 km hold no position. They are 16.05 to 19.00,
29.50 to 30.63, 38.62 to 46.09, 52.95 to 54.14, 54.51 to 56.05 and 56.60 to
59.10 km. The first is mostly the area shaded as F5 at Bridge Creek, which is
printed black. In the third, contours, pointers and more black areas leave no
dash standing alone.

### Beside the pins

Eleven rows of Table 2 are pinned between the two ends of the midline. Seven
of them have a position of the center line within 200 m along the midline.
The table gives the nearest one.

| Row of Table 2 | Place as printed | Pin, km | Panel | Position, km | Left of the midline, m |
| --- | --- | --- | --- | --- | --- |
| 4 | Newcastle (near Interstate 44 and State Highway 76) | 26.13 | Fourth | 26.04 | +30 |
| 5 | Newcastle (near Interstate 44 and State Highway 37) | 33.72 | Fourth | 33.56 | -65 |
| 6 | Oklahoma City (southwest city limits at Canadian River and Cleveland County line) | 34.89 | Fourth | 35.02 | -92 |
| 9 | Oklahoma City (city limits at Eastern Ave.) | 47.39 | Fifth | 47.54 | -20 |
| 10 | Oklahoma City (SE 89th St. and Oklahoma County line) | 48.50 | Fifth | 48.48 | -40 |
| 11 | Del City (city limits at SE 44th St.) | 54.41 | Sixth | 54.51 | -42 |
| 13 | Midwest City (city limits at SE 29th St. and Sooner Rd.) | 56.09 | Sixth | 56.05 | -115 |

Row 4 has a second position 193 m before the pin, in the third panel, at
+37 m. Row 10 has a second position 32 m before the pin, in the sixth panel,
at -99 m. Rows 1, 3, 7 and 8 have none within 200 m.

## What the panels say about a pin

No panel prints a time. Three labels were compared with the positions of the
package. The two for Bridge Creek are in the figure record. The third stands
in the fifth panel, reads "Shields Ave. Overpass" and has a pointer that ends
on the path at about x 2190 and y 525. Row 8 of Table 2 is "Moore (Interstate
35 and Shields Blvd.)", and the package places it from the point where the
Census lines of those two roads meet. The end of the pointer lies 112 m from
the pin of that row. It was read by eye to about 20 px, which is 95 m.

The other labels with pointers name Country Place, Westmoore High School,
Eastlake Estates, Emerald Springs Apartments, Regency Park, Kelley
Elementary, Highland Park, Del Aire, a car dealership and motels, and two
mark the areas of Inset A and Inset B. Table 2 names none of them.

## What this changes

At the positions read, the marker of the replay passes up to 202 m to one side
of the line the survey drew. Whether the replay should show the drawn line
beside the midline is a choice about what the museum says. It is not made
here.

## Limits

1. The road files are of 2010 and the figure is of 2002 or earlier. A road
   moved between the two would show as a distance left at its crossing. The
   largest among the 50 kept is 37 m.
2. The outer contour of the figure was not traced. Laid over the panels, the
   ring of the KML runs outside it southeast of the path near Bridge Creek.
   The midline is computed from that ring.
