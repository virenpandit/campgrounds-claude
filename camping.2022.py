#!/usr/bin/env python3

import argparse
import json
import logging
import logging.config
import http.client, urllib
import sys
from datetime import datetime, timedelta

import requests
from fake_useragent import UserAgent

# THIS CODE WORKS OFF THE CORE AVAILABILITY API:
### https://www.recreation.gov/api/camps/availability/campground/232508/month?start_date=2021-07-01T00%3A00%3A00.000Z

LOG = logging.getLogger(__name__)
formatter = logging.Formatter("%(asctime)s - %(process)s - %(levelname)s - %(message)s")
sh = logging.StreamHandler()
sh.setFormatter(formatter)
LOG.addHandler(sh)

# LOG.setLevel(logging.INFO)
LOG.setLevel(logging.DEBUG)

BASE_URL = "https://www.recreation.gov"
MAIN_PAGE_ENDPOINT = "/api/camps/campgrounds/"

INPUT_DATE_FORMAT = "%Y-%m-%d"

SUCCESS_EMOJI = "***** >>> GOT >> ***** GOT"
FAILURE_EMOJI = "Nothing for: "

headers = {"User-Agent": UserAgent().random}

campsite_id = "."
facility_id = "."

def format_date(date_object):
    date_formatted = datetime.strftime(date_object, "%Y-%m-%dT00:00:00Z")
    return date_formatted


def valid_date(s):
    try:
        return datetime.strptime(s, INPUT_DATE_FORMAT)
    except ValueError:
        msg = "Not a valid date: '{0}'.".format(s)
        raise argparse.ArgumentTypeError(msg)

def daterange(start_date, end_date):
    for n in range(int((end_date - start_date).days)):
        yield start_date + timedelta(n)

def generate_params(start, end):
    params = {"start_date": format_date(start)}
    # LOG.debug("Returning Date: {}".format(params))
    return params


def send_request(url, params):
    # LOG.debug("send_request(Url: {} and Params: {})".format(url, params))
    resp = requests.get(url, params="", headers=headers)
    if resp.status_code != 200:
        raise RuntimeError(
            "failedRequest",
            "ERROR, {} code received from {}: {}".format(
                resp.status_code, url, resp.text
            ),
        )
    return resp.json()


def get_park_availability_info(park_id, params):
    yyyy = datetime.strptime(params['start_date'], "%Y-%m-%dT00:00:00Z").year
    target_start_date =  datetime.strptime(params['start_date'], "%Y-%m-%dT00:00:00Z")
    mm = target_start_date.strftime('%m')
    url = "https://www.recreation.gov/api/camps/availability/campground/{}/month?start_date={}-{}-01T00%3A00%3A00.000Z".format(park_id, yyyy, mm)

    # LOG.debug("Sending Request for URL: {}".format(url))
    return send_request(url, params)


def get_name_of_site(park_id):
    url = "{}{}{}".format(BASE_URL, MAIN_PAGE_ENDPOINT, park_id)
    resp = send_request(url, {})
    return resp["campground"]["facility_name"]


def get_num_available_sites(resp, start_date, end_date):
    maximum = resp["count"]

	# Extract the loop attribute from the first campsite
    campsite_ids = list(resp["campsites"].keys())
    first_campsite_loop = resp["campsites"][campsite_ids[1]]["loop"]
    LOG.debug("Campsite name: %s", first_campsite_loop)

    # LOG.debug("Maximum Campgrounds at {} site: {}".format(resp["campground"]["facility_name"], maximum))
    # LOG.debug("Maximum Campgrounds at {} site, Loop: {}".format(resp["campground"]["facility_name"], resp["loop"]))

    LOG.debug("Maximum Campgrounds: {}".format(maximum))
    # LOG.debug("Resp.Values: {}", format(resp.values()))
    days_requested = 0
    days_available = 0
    num_days = (end_date - start_date).days
    dates = [end_date - timedelta(days=i) for i in range(1, num_days + 1)]
    dates = set(format_date(i) for i in dates)

    available_dates = ""
    for single_date in daterange(start_date, end_date):
        days_requested += 1
        found_for_date = False
        # LOG.debug("Checking for date: {}".format(single_date))

        for key, value in resp["campsites"].items():
            if found_for_date == False:
                for calendar_date in value['availabilities']:
                    if value['availabilities'][calendar_date].lower() == "available" and calendar_date == format_date(single_date):
                        # LOG.debug("FOUND for single_date: {}, calendar_date {}, {}".format(single_date, calendar_date, value['availabilities'][calendar_date]))
                        available_dates = available_dates + single_date.strftime("%Y-%m-%d") + " "
                        found_for_date = True
                        days_available += 1
                        break;

    # LOG.debug("Found availability for dates: {}".format(available_dates))
    return days_requested, days_available, maximum, available_dates


def _main(parks):
    out = []
    availabilities = False
    conn = http.client.HTTPSConnection("api.pushover.net:443")
    for park_id in parks:
        params = generate_params(args.start_date, args.end_date)
        # LOG.debug("Checking for {} with these params: {}".format(park_id, params))
        park_information = get_park_availability_info(park_id, params)
        # LOG.debug(
         #     "Information for {}: {}".format(
           #       park_id, json.dumps(park_information, indent=1)
            # )
        # )
        name_of_site = get_name_of_site(park_id)
        days_requested, days_available, maximum, available_dates = get_num_available_sites(
            park_information, args.start_date, args.end_date
        )
        if days_available and days_available > 0:
            emoji = SUCCESS_EMOJI
            availabilities = True
        else:
            emoji = FAILURE_EMOJI

        out.append(
            "{} {} ({}): {} site(s) available out of {} site(s)".format(
                emoji, name_of_site, park_id, days_available, maximum
            )
        )

    if days_available > 0:
        LOG.error(
            "FOUND. There are campsites available. Campsite: {}, Campsite_Id: {}, Requested: {}, Available: {}. Dates: {}!!!".format(name_of_site, park_id, days_requested, days_available, available_dates)
        )
        conn.request("POST", "/1/messages.json",
              urllib.parse.urlencode({
                "token": "a7oy84y8ezamwyrqb5mzjj72qit1ch",
                "user": "ubtdz467pauczrmrfhsi2xyexqymm8",
                "message": "FOUND. There are ({}) campsites available now: Campsite: {}, Campsite_Id: {}".format(days_available, name_of_site, park_id),
              }), { "Content-type": "application/x-www-form-urlencoded" })
        conn.getresponse()
    else:
        print("There are no campsites available :(")
    print("\n".join(out))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--debug", "-d", action="store_true", help="Debug log level")
    parser.add_argument(
        "--start-date", required=True, help="Start date [YYYY-MM-DD]", type=valid_date
    )
    parser.add_argument(
        "--end-date",
        required=True,
        help="End date [YYYY-MM-DD]. You expect to leave this day, not stay the night.",
        type=valid_date,
    )
    parser.add_argument(
        dest="parks", metavar="park", nargs="+", help="Park ID(s)", type=int
    )
    parser.add_argument(
        "--stdin",
        "-",
        action="store_true",
        help="Read list of park ID(s) from stdin instead",
    )

    args = parser.parse_args()

    # if args.debug:
      #   LOG.setLevel(logging.DEBUG)

    parks = args.parks or [p.strip() for p in sys.stdin]

    try:
        _main(parks)
    except Exception:
        print("Something went wrong")
        raise

