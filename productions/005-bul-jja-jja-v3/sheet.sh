# contact sheet of video frames: bash sheet.sh video.mp4 out.png columns 0,10,20
f=$(echo "$4" | sed 's/\([0-9]*\),*/eq(n\\,\1)+/g; s/+$//'); n=$(echo "$4" | tr , '\n' | wc -l); ffmpeg -v error -y -i "$1" -vf "select=$f,scale=360:-1,tile=$3x$(( (n+$3-1)/$3 ))" -frames:v 1 -update 1 "$2"
