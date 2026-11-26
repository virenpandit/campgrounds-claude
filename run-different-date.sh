#!/bin/bash

SUCCESS_SEARCH=">>> GOT >>"
# SUCCESS_SEARCH="There are no campsites available"

while [ 1 ] ; do
	# output=`python3 camping.py --start-date 2020-10-02 --end-date 2019-10-03 232452 232449 232450 232447 | grep -v "Nothing for";`
	# Yosemite: 
	output=`py camping.py --start-date 2022-10-01 --end-date 2022-10-02 232447`
	# output=`py camping.py --start-date 2021-07-23 --end-date 2021-07-24 232123`
	# Yosemite - 2021-07-11 232449 232450 232447 232448`
	# 232449 is North Pines - https://www.recreation.gov/camping/campgrounds/232449
	# 232450 is Lower Pines - https://www.recreation.gov/camping/campgrounds/232450
	# 232447 is Upper Pines - https://www.recreation.gov/camping/campgrounds/232447
	# Removing Crane Flats - 232452 - https://www.recreation.gov/camping/campgrounds/232452
	# Removing Hogdon Meadow - 232451 - https://www.recreation.gov/camping/campgrounds/232451
	# 232448 is Tuolumne Meadows - https://www.recreation.gov/camping/campgrounds/232448
	# 232123 is Whitney Portal - https://www.recreation.gov/camping/campgrounds/232123


	# Test Campground
	# Blackwoods Campground (232508)
	# Acadia National Park
	# https://www.recreation.gov/camping/campgrounds/232508?tab=campsites
	### output=`py camping.py --start-date 2021-09-06 --end-date 2021-09-10 232508`


	echo "$output" | grep "$SUCCESS_SEARCH" ; 
	if [ $? -eq 0 ] ; then 
		echo "`date` Campgrounds found"
		echo "$output"

		osascript -e 'set volume output muted FALSE'
		osascript -e 'set volume output volume 100'
		for j in 1 2 3 4 5; do afplay "/System/Library/Sounds/Glass.aiff"; done
		osascript -e 'set volume output muted TRUE'

	#	osascript -e 'tell app "System Events" to display dialog "Yosemite campsites found!!"'

	# 	node ./sendmail2.js "Campsites found!" "$output"

	else
		echo "`date` Still Scanning..."

	#	osascript -e 'set volume output muted FALSE'
	#	osascript -e 'set volume output volume 60'
	#   for j in 1 ; do afplay "/System/Library/Sounds/Submarine.aiff"; done
	#	osascript -e 'set volume output muted TRUE'
		# node ./sendmail2.js "Still Scanning..." "$output"

	fi;

	sleep 7 ; 
done;

