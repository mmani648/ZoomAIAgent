
from langchain.tools import Tool
import requests
import json
import os
 

data = {
    "grant_type": "account_credentials",
    "account_id": os.environ.get("ZOOM_ACCOUNT_ID"),
    "client_id": os.environ.get("ZOOM_CLIENT_ID"),
    "client_secret": os.environ.get("ZOOM_CLIENT_SECRET")
}
response = requests.post("https://zoom.us/oauth/token", data=data)

tokens = response.json()
headers = {
  "Authorization": f"Bearer {tokens['access_token']}"
}

s = requests.Session()
s.headers.update(headers)


def add_attendees(email, firstname, lastname):
  
  data = {'email': email, "first_name": firstname, 'last_name': lastname}
  r = requests.post("https://api.zoom.us/v2/meetings/me/registrants",
                    headers=headers,
                    json=data)
  print(r.text)


def countcheck(meetingid):
 

  r = requests.get(f"https://api.zoom.us/v2/webinars/{meetingid}/registrants",
                   headers=headers)
  rs = requests.get("https://api.zoom.us/v2/webinars", headers=headers)

  with open("data.json", "w") as f:
    f.write(r.text)

  return r.json()['total_records']


def getemails(meeting_id):

  message = "First Name,Last Name,Email Address,id\n"
  emails = []

  r = requests.get(
    f"https://api.zoom.us/v2/webinars/{meeting_id}/registrants?page_size=300",headers=headers)
  open("rawhs.json", "w").write(json.dumps(r.json(), indent=4))
  while True:
    print(r)

    open("data.json", "w").write(json.dumps(r.json(), indent=4))
    data = r.json()['registrants']
    open("data.json", "w").write(json.dumps(data, indent=4))
    for atten in data:
      d = f"{atten.get('first_name')},{atten.get('last_name')},{atten.get('email')},{atten.get('id')}\n"
      message += d
      emails.append(atten.get('email'))
    next = r.json().get('next_page_token')
    if next == "":
      open("new.csv", "w",encoding="utf-8").write(message)
      return message
    print(f"https://api.zoom.us/v2/webinars/{meeting_id}/registrants??page_size=300&next_page_token={next}")
    r = requests.get(
      f"https://api.zoom.us/v2/webinars/{meeting_id}/registrants?page_size=300&next_page_token={next}",headers=headers)
    
    return list(set(emails ))
    open("wwdata.json", "w").write(json.dumps(r.json(), indent=4))
    
def AddAttendees(first_name,lastname,email,webinar_id):

  r = s.post(f"https://api.zoom.us/v2/webinars/{webinar_id}/registrants",json={"first_name":first_name,"email":email,"last_name":lastname})
  print(r.text)
  open("data.json","w").write(json.dumps(r.json()))


def getPastWebinars(q):
    print("Query - ",q)
    r = s.get("https://api.zoom.us/v2/users/me/webinars?type=past")
    open("data.json", "w").write(json.dumps(r.json(), indent=4))
    webinars = r.json().get("webinars", [])
    return [{"topic": w.get("topic"), "id": w.get("id"),"WebinarDate": w.get("start_time")} for w in webinars]

def getUpcomingWebinars(q):
    r = s.get("https://api.zoom.us/v2/users/me/webinars?type=upcoming")
    open("data.json", "w").write(json.dumps(r.json(), indent=4))
    webinars = r.json().get("webinars", [])
    return [{"topic": w.get("topic"), "id": w.get("id"),"WebinarDate": w.get("start_time")} for w in webinars]


def getWebinarRecordings(webinar_id):
    print("Webinar ID - ",webinar_id)
    r = s.get(f"https://api.zoom.us/v2/meetings/{webinar_id}/recordings")
    data = r.json()
    share_url   = data.get("share_url")
    print("Share URL - ",share_url)
    password   = data.get("password")
    topic = data.get("topic")
    start_time = data.get("start_time")
    rec =f"Recording url for {topic} {start_time}  {share_url} and password is {password}"
    return rec



def getWebinarDetails(webinar_id):
    print("Webinar ID - ",webinar_id)

    r = requests.get(f"https://api.zoom.us/v2/webinars/{webinar_id}",headers=headers)
    webinar = r.json()
    open("data.json", "w").write(json.dumps(webinar, indent=4))
    return {"topic": webinar.get("topic"),
            "id": webinar.get("id"),
            "WebinarDate": webinar.get("start_time"),
            "registration_url": webinar.get("registration_url"),
            "timezone": webinar.get("timezone")

            }


def getPanelists(webinar_id):
    print("Webinar ID - ",webinar_id)
    r = requests.get(f"https://api.zoom.us/v2/webinars/{webinar_id}/panelists",headers=headers)
    webinar = r.json()
    open("data.json", "w").write(json.dumps(webinar, indent=4))
    return webinar.get("panelists", [])

getPastWebinars_ =Tool(name="getPastWebinars",
     func=getPastWebinars,
     description="Retrieves past webinars json data from Zoom API"
)

getWebinarRecordings_ = Tool(name="getWebinarRecordings",
     func=getWebinarRecordings,
     description="Retrieves webinar recordings like this recording url and password"
)

getUpcomingWebinars_ = Tool(name="getUpcomingWebinars",
     func=getUpcomingWebinars,
     description="Retrieves upcoming webinars json data from Zoom API"
)


getWebinarDetails_ = Tool(name="getWebinarDetails",
     func=getWebinarDetails,
        description="Retrieves webinar details like this topic, id, WebinarDate, registration_url, timezone"
)

getPanelists_ = Tool(name="getPanelists",
        func=getPanelists,
            description="Retrieves specific webinar panelists from webinar id json data from Zoom API join url, name, email"
    )
