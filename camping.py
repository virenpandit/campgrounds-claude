import sys
import argparse
import requests
from fake_useragent import UserAgent
from datetime import datetime, timedelta
import logging
import logging.config

LOG = logging.getLogger(__name__)
formatter = logging.Formatter("%(asctime)s - %(process)s - %(levelname)s - %(message)s")
sh = logging.StreamHandler()
sh.setFormatter(formatter)
LOG.addHandler(sh)

# LOG.setLevel(logging.INFO)
LOG.setLevel(logging.DEBUG)

def get_data_from_api(campground_id, start_date):
    url = f"https://www.recreation.gov/api/camps/availability/campground/{campground_id}/month?start_date={start_date}-01T00%3A00%3A00.000Z"
    # LOG.debug("URL: %s", url)
    headers = {"User-Agent": UserAgent().random}
    response = requests.get(url, params="", headers=headers)
    # LOG.debug("Response: %s", response)
    if response.status_code == 200:
        data = response.json()
        return data
    else:
        print(f"Failed to fetch data for campground ID: {campground_id}")
        return None

def get_unique_loop_values(data):
    loops = set()
    for campsite in data['campsites'].values():
        loop = campsite.get('loop')
        if loop:
            loops.add(loop)
    return list(loops)

def search_availabilities(data, start_date, end_date):
    available_campsites = set()
    for campsite in data['campsites'].values():
        availabilities = campsite.get('availabilities')
        if availabilities:
            for date, status in availabilities.items():
                date_obj = datetime.strptime(date[:10], "%Y-%m-%d")
                if start_date <= date_obj <= end_date and status == 'Available':
                    available_campsites.add(campsite['campsite_id'])
                    print("campsite_id:", campsite['campsite_id'])

    count = len(available_campsites)
    if count > 0:
        print(f"***** >>> GOT >> ***** {count} campsites are available.")
    else:
        print("No campsites available.")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Find available campsites.')
    parser.add_argument('--start-date', type=str, help='Start date in yyyy-mm-dd format')
    parser.add_argument('--end-date', type=str, help='End date in yyyy-mm-dd format')
    parser.add_argument('campground_ids', nargs='+', type=int, help='Campground IDs')

    args = parser.parse_args()

    start_date_str = args.start_date
    end_date_str = args.end_date
    campground_ids = args.campground_ids

    LOG.debug("Searching between dates: %s and %s", start_date_str, end_date_str)

    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_date = datetime.strptime(end_date_str, "%Y-%m-%d")

    # if start_date.day != 1:
    #    start_date = start_date.replace(day=1)

    for campground_id in campground_ids:
        data = get_data_from_api(campground_id, start_date.strftime("%Y-%m"))
        if data:
            loop_values = get_unique_loop_values(data)
            print("Camp Name(s):", loop_values, end=" ")
            search_availabilities(data, start_date, end_date)
            print("-------------------------")
        else:
        	print("No data")

