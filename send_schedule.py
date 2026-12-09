import requests
from icalendar import Calendar
from datetime import datetime
import os

WEBHOOK_URL = os.environ['WEBHOOK_URL']
ICAL_URL = "https://lk.asu.ru/timetable/ical/token/?t=400c30801dd0103f372cfa5cb9e41dfc"

def get_today_schedule():
    try:
        response = requests.get(ICAL_URL)
        cal = Calendar.from_ical(response.text)
        
        today = datetime.now().date()
        lessons = []
        
        for component in cal.walk():
            if component.name == "VEVENT":
                start = component.get('dtstart').dt
                
                # Если время без часового пояса, берем дату напрямую
                event_date = start.date() if hasattr(start, 'date') else start
                
                if event_date == today:
                    time_str = start.strftime("%H:%M") if hasattr(start, 'strftime') else str(start)[11:16]
                    summary = str(component.get('summary', ''))
                    location = str(component.get('location', '') or "Аудитория не указана")
                    
                    lessons.append(f"**{time_str}** — {summary}\n📍 {location}")
        
        return sorted(lessons)
    except Exception as e:
        return [f"⚠️ Ошибка получения расписания: {str(e)}"]

def send_to_discord(lessons):
    if not lessons:
        message = "📚 **Сегодня занятий нет**"
    else:
        message = "📅 **Расписание на сегодня:**\n\n" + "\n\n".join(lessons)
    
    data = {"content": message}
    requests.post(WEBHOOK_URL, json=data)

if __name__ == "__main__":
    lessons = get_today_schedule()
    send_to_discord(lessons)
