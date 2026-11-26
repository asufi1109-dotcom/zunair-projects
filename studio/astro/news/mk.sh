P=../rem/public
mk(){ ffmpeg -v error -y -ss $3 -t $4 -i $2 -an -vf "$5,scale=1920:1080:flags=lanczos,unsharp=5:5:0.7:3:3:0.3,fps=30,setsar=1" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p $P/$1.mp4; }
H="crop=iw*0.68:ih*0.68:iw*0.16:ih*0.03"
mk r_a_pad success.mp4 0.5 5 "$H" &
mk r_a_cabin success.mp4 11 5 "$H"; wait
mk r_a_liftoff success.mp4 18 10 "$H" &
mk r_a_ascent success.mp4 48 12 "$H"; wait
mk r_a_onboard success.mp4 74 8 "$H" &
mk r_a_liftoff2 soar.mp4 1 10 "crop=1080:608:0:640"; wait
mk r_a_sep soar.mp4 19.5 4 "crop=1080:608:0:900" &
mk r_a_earth soar.mp4 53 9 "crop=1080:608:0:1150"; wait
mk r_a_cabin2 soar.mp4 64 10 "crop=1080:608:0:600" &
mk r_a_aliwave sendoff.mp4 29 4.5 "crop=720:405:330:600"; wait
mk r_a_crowd sendoff.mp4 33 3.5 "crop=1080:608:0:640" &
mk r_a_salute sendoff.mp4 10 3.3 "crop=1080:608:0:560"; wait
mk r_a_wave3 sendoff.mp4 20.2 6 "crop=1080:608:0:620" &
mk r_a_bus sendoff.mp4 40 3.5 "crop=1080:608:0:640"; wait
Z="crop=iw*0.5:ih*0.5:iw*0.25:ih*0.06"
mk r_a_ali1 launchpad.mp4 20 7 "$Z" &
mk r_a_ali2 launchpad.mp4 60 7 "$Z"; wait
mk r_a_ali3 launchpad.mp4 130 7 "$Z" &
mk r_a_ali4 launchpad.mp4 200 7 "$Z"; wait
mk r_a_crew3 launchpad.mp4 245 12 "crop=iw*0.8:ih*0.72:iw*0.1:ih*0.0" &
mk r_a_crew4 friend.mp4 16 13 "crop=iw*0.84:ih*0.66:iw*0.08:ih*0.08"; wait
mk r_a_ali6 friend.mp4 0.2 9 "$Z" &
mk r_a_spokes unveil.mp4 10 6 "crop=iw*0.6:ih*0.6:iw*0.2:ih*0.04"; wait
mk r_a_hall unveil.mp4 40 6 "crop=iw*0.75:ih*0.66:iw*0.12:ih*0.06" &
mk r_a_portraits unveil.mp4 62 6 "crop=iw*0.58:ih*0.58:iw*0.42:ih*0.14"; wait
