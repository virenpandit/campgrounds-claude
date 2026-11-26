osascript -e 'set volume output muted FALSE'
osascript -e 'set volume output volume 100'
for j in 1 2 3 4 5 ; do afplay /System/Library/Sounds/Glass.aiff; done
osascript -e 'set volume output muted TRUE'
