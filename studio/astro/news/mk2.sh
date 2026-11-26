P=../rem/public
mk(){ ffmpeg -v error -y -ss $3 -t $4 -i $2 -an -vf "$5,scale=1920:1080:flags=lanczos,unsharp=5:5:0.7:3:3:0.3,fps=30,setsar=1" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p $P/$1.mp4; }
Z="crop=iw*0.5:ih*0.5:iw*0.25:ih*0.06"
mk r_a_ali1 launchpad.mp4 35 7 "$Z" &
mk r_a_aliwave sendoff.mp4 29 4.5 "crop=720:405:0:590"; wait
mk r_a_liftoff2 soar.mp4 4.2 7 "crop=1080:608:0:640" &
mk r_a_earth soar.mp4 57.5 5 "crop=1024:576:28:1170"; wait
mk r_a_crew4 friend.mp4 16 13 "crop=iw*0.8:ih*0.62:iw*0.13:ih*0.1"
