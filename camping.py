import sys
import argparse
import requests
from datetime import datetime, timedelta
import logging

LOG = logging.getLogger(__name__)
formatter = logging.Formatter("%(asctime)s - %(process)s - %(levelname)s - %(message)s")
sh = logging.StreamHandler()
sh.setFormatter(formatter)
LOG.addHandler(sh)
LOG.setLevel(logging.INFO)

API_URL = "https://www.recreation.gov/api/camps/availability/campground/{}/month"
CAMPGROUND_URL = "https://www.recreation.gov/camping/campgrounds/{}"
SUCCESS_MARKER = "***** >>> GOT >> *****"

# recreation.gov returns 403 for non-browser User-Agents (e.g. python-requests),
# so always send a desktop browser UA.
FALLBACK_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def get_user_agent():
    try:
        from fake_useragent import UserAgent
        return UserAgent(platforms="desktop").random
    except Exception:
        return FALLBACK_UA


def get_month_from_api(campground_id, month_start):
    # The API only accepts the FIRST day of a month as start_date
    # (any other day returns 400 "Only the first of the month is allowed").
    params = {"start_date": month_start.strftime("%Y-%m-01T00:00:00.000Z")}
    headers = {"User-Agent": get_user_agent(), "Accept": "application/json"}
    try:
        response = requests.get(API_URL.format(campground_id), params=params,
                                headers=headers, timeout=30)
    except requests.RequestException as e:
        print(f"Failed to fetch data for campground ID {campground_id}: {e}")
        return None
    if response.status_code != 200:
        print(f"Failed to fetch data for campground ID {campground_id}: "
              f"HTTP {response.status_code} {response.text[:200]}")
        return None
    return response.json()


def months_between(first_night, last_night):
    month = first_night.replace(day=1)
    while month <= last_night:
        yield month
        month = (month.replace(day=28) + timedelta(days=4)).replace(day=1)


def get_data_from_api(campground_id, first_night, last_night):
    """Fetch every month the stay touches and merge the campsites together."""
    merged = {}
    for month in months_between(first_night, last_night):
        data = get_month_from_api(campground_id, month)
        if data is None:
            return None
        for cid, site in data.get("campsites", {}).items():
            if cid in merged:
                merged[cid]["availabilities"].update(site.get("availabilities") or {})
            else:
                site["availabilities"] = dict(site.get("availabilities") or {})
                merged[cid] = site
    return {"campsites": merged}


def get_unique_loop_values(data):
    return sorted({c.get("loop") for c in data["campsites"].values() if c.get("loop")})


def search_availabilities(data, nights, campground_id):
    """A site counts only if it is 'Available' on EVERY night of the stay."""
    night_keys = [n.strftime("%Y-%m-%dT00:00:00Z") for n in nights]
    available = []
    for campsite in data["campsites"].values():
        avail = campsite.get("availabilities") or {}
        if all(avail.get(k) == "Available" for k in night_keys):
            available.append(campsite)

    if available:
        print(f"{SUCCESS_MARKER} {len(available)} campsites are available "
              f"for all {len(nights)} night(s). {CAMPGROUND_URL.format(campground_id)}")
        for c in sorted(available, key=lambda c: c.get("site", "")):
            print(f"  site {c.get('site')} ({c.get('campsite_type')}) "
                  f"https://www.recreation.gov/camping/campsites/{c['campsite_id']}")
    else:
        print("No campsites available.")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Find available campsites.')
    parser.add_argument('--start-date', type=str, required=True,
                        help='Check-in date (first night) in yyyy-mm-dd format')
    parser.add_argument('--end-date', type=str, required=True,
                        help='Check-out date in yyyy-mm-dd format (not a night you stay). '
                             'If equal to start date, a single night is searched.')
    parser.add_argument('campground_ids', nargs='+', type=int, help='Campground IDs')
    args = parser.parse_args()

    start_date = datetime.strptime(args.start_date, "%Y-%m-%d")
    end_date = datetime.strptime(args.end_date, "%Y-%m-%d")
    if end_date <= start_date:
        end_date = start_date + timedelta(days=1)
    nights = [start_date + timedelta(days=i) for i in range((end_date - start_date).days)]

    LOG.info("Searching nights %s .. %s (checkout %s)",
             nights[0].date(), nights[-1].date(), end_date.date())

    for campground_id in args.campground_ids:
        data = get_data_from_api(campground_id, nights[0], nights[-1])
        if data:
            print("Camp Name(s):", get_unique_loop_values(data), end=" ")
            search_availabilities(data, nights, campground_id)
            print("-------------------------")
        else:
            print("No data")
