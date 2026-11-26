mk(){ # name src start dur crop
ffmpeg -v error -y -ss $3 -t $4 -i $2 -an -vf "$5,scale=1920:1080:flags=lanczos,unsharp=5:5:0.8:3:3:0.4,fps=30,setsar=1" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p real/$1.mp4 & }
D="crop=iw*0.58:ih*0.58:iw*0.21:ih*0.18"
mk r_mine1 hd_9xJBIbvhYFY.mp4 1 13 "$D"
mk r_mine2 hd_9xJBIbvhYFY.mp4 42 13 "$D"
wait
mk r_mine3 hd_9xJBIbvhYFY.mp4 126 11 "$D"
mk r_gwcoast hd_7gkqVsWJOPY.mp4 12 6 "$D"
wait
mk r_gwport hd_7gkqVsWJOPY.mp4 24 6 "$D"
mk r_gwport2 hd_7gkqVsWJOPY.mp4 60 12 "$D"
wait
mk r_sign hd_7gkqVsWJOPY.mp4 6 5 "$D"
mk r_bristow hd_4x.mp4 34 10 "crop=iw*0.86:ih*0.86:iw*0.07:ih*0.1"
wait
mk r_forum hd_4x.mp4 0 8 "crop=iw*0.86:ih*0.86:iw*0.07:ih*0.1"
mk r_audience hd_4x.mp4 408 8 "crop=iw*0.86:ih*0.86:iw*0.07:ih*0.1"
wait
mk r_pm1 hd_1VzqgaA-pP8.mp4 0.5 5 "crop=iw*0.9:ih*0.9:iw*0.05:ih*0.05"
mk r_pm2 hd_1VzqgaA-pP8.mp4 22.5 6 "crop=iw*0.9:ih*0.9:iw*0.05:ih*0.05"
wait
