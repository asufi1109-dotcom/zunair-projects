from make import *
Y=(255,222,0); Wh=(255,255,255)
build('bg_plastic1.png',[[('پاکستان نے',Y),('پلاسٹک کے کچرے سے',Wh),('اینٹیں بنا ڈالیں!',Y)]],'cut_ss5.png','out/Plastic-1.jpg',ph=570)
build('bg_plastic2.png',[[('کچرے سے گھر اور سڑکیں!',Wh),('دنیا حیران',Y)]],'src/ss1.png','out/Plastic-2.jpg',ph=570,crop=(250,40,830,1080))
build('bg_plastic3.png',[[('جو کچرا ہم پھینکتے تھے',Wh),('وہی اب سونا بن گیا!',Y)]],'cut_ss4.png','out/Plastic-3.jpg',ph=570,px=-60,crop=(150,0,1760,1500))
build('bg_health1.png',[[('سرکاری ہسپتال میں',Wh),('روبوٹ آپریشن!',Y),('پاکستان نے کمال کر دیا',Wh)]],'cut_mn3.png','out/Health-1.jpg',ph=570,crop=(0,0,1383,1109))
build('bg_health2.png',[[('اب ایئر ایمبولینس',Y),('گاؤں تک پہنچ گئی!',Wh)]],'src/mn1.png','out/Health-2.jpg',ph=570,crop=(180,30,900,1080))
build('bg_health3.png',[[('گاؤں کا مریض،',Wh),('شہر کا ڈاکٹر!',Y),('پاکستان کا نیا ہیلتھ سسٹم',Wh)]],'cut_mn5.png','out/Health-3.jpg',ph=570,crop=(130,0,640,540))
