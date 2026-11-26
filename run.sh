#!/bin/bash

SUCCESS_SEARCH=">>> GOT >>"
# SUCCESS_SEARCH="There are no campsites available"

function python() {
    command python3 "$@"
}

function pip() {
    command pip3 "$@"
}

# Create and activate virtual environment (only create if not already created)
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate the virtual environment
source venv/bin/activate

# Install the 'requests' package if not installed
pip show requests &> /dev/null
if [ $? -ne 0 ]; then
    pip install requests
fi

# Install the 'fake_useragent' package if not installed
pip show fake_useragent &> /dev/null
if [ $? -ne 0 ]; then
    pip install fake_useragent
fi

while [ 1 ] ; do
	# output=`python3 camping.py --start-date 2020-10-02 --end-date 2019-10-03 232452 232449 232450 232447 | grep -v "Nothing for";`
	# Yosemite: 

	# output=`/usr/local/bin/python3 camping.py --start-date 2024-09-13 --end-date 2024-09-15 232449 232450 232447`
	output=`python camping.py --start-date 2026-11-26 --end-date 2026-11-29 232449 232450 232447`

	# output=`/usr/local/bin/python3 camping.py --start-date 2023-06-16 --end-date 2023-06-16 232508`

	# output=`/usr/local/bin/python3 camping.py --start-date 2023-06-10 --end-date 2023-06-11 233683`
	# output=`py camping.py --start-date 2021-07-23 --end-date 2021-07-24 232123`
	# Yosemite - 2021-07-11 232449 232450 232447 232448`
	# 232449 is North Pines - https://www.recreation.gov/camping/campgrounds/232449
	# 232450 is Lower Pines - https://www.recreation.gov/camping/campgrounds/232450
	# 232447 is Upper Pines - https://www.recreation.gov/camping/campgrounds/232447
	# Removing Crane Flats - 232452 - https://www.recreation.gov/camping/campgrounds/232452
	# Removing Hodgdon Meadow - 232451 - https://www.recreation.gov/camping/campgrounds/232451
	# 232448 is Tuolumne Meadows - https://www.recreation.gov/camping/campgrounds/232448
	# 232123 is Whitney Portal - https://www.recreation.gov/camping/campgrounds/232123
	
	# Silver Lake Campground Yosemite East - https://www.recreation.gov/camping/campgrounds/234330
	# Oh Ridge Campground Yosemite East - https://www.recreation.gov/camping/campgrounds/232269
	# Trumbull Lake Campground Yosemite East - https://www.recreation.gov/camping/campgrounds/232117
	# Honeymoon Flat Yosemite East - https://www.recreation.gov/camping/campgrounds/232058

	# Test Campground
	# Blackwoods Campground (232508)
	# Acadia National Park
	# https://www.recreation.gov/camping/campgrounds/232508?tab=campsites
	### output=`py camping.py --start-date 2021-09-06 --end-date 2021-09-10 232508`

	# echo "$output"

	echo "$output"
	echo "$output" | grep "$SUCCESS_SEARCH" ; 
	if [ $? -eq 0 ] ; then 
		echo "`date` Campgrounds found"
		echo "$output"

		osascript -e 'set volume output muted FALSE'
	#	osascript -e 'set volume output volume 100'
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

	sleep 11 ; 
done;

# Deactivate the virtual environment
deactivate

