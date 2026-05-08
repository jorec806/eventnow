from datetime import date, time

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from accounts.models import Subscription
from events.models import Event, Session, Track


DEMO_PASSWORD = "password123"


EVENT_GROUPS = [
    {
        "topic": "Music",
        "events": [
            ("Live Music Production Day", "Music production, mixing, mastering and live performance workflows.", "Fortitude Music Hall"),
            ("Indie Artists Growth Summit", "A practical event for independent artists, bands and music creators.", "Brisbane Powerhouse"),
        ],
        "tracks": ["Production", "Performance", "Industry"],
        "sessions": [
            ("Mixing Vocals for Small Studios", "Learn simple vocal mixing workflows for home and project studios.", "Mia Campbell"),
            ("Live Looping Performance Basics", "Build a live set with looping, controllers and stage-ready timing.", "Noah Singh"),
            ("Publishing Music Online", "Understand distribution, royalties and release planning for independent artists.", "Olivia Chen"),
            ("Building a Fan Community", "Plan content, events and email touchpoints for long-term audience growth.", "Liam Walker"),
        ],
    },
    {
        "topic": "Art",
        "events": [
            ("Digital Art And Illustration Expo", "Digital illustration, portfolio building and creative workflows.", "Queensland Art Gallery"),
            ("Contemporary Gallery Practice Day", "A practical event for artists, curators and small gallery teams.", "Metro Arts Brisbane"),
        ],
        "tracks": ["Creative Practice", "Portfolio", "Gallery"],
        "sessions": [
            ("Color Systems for Digital Work", "Use palettes and references to create consistent visual work.", "Ava Nguyen"),
            ("Portfolio Review Foundations", "Structure an artist portfolio for commissions and applications.", "Ethan Morris"),
            ("Pricing Creative Work", "Simple methods for pricing commissions, prints and client work.", "Sofia Patel"),
            ("Exhibition Planning Basics", "Plan space, labels, timing and installation needs for small exhibitions.", "Grace Turner"),
        ],
    },
    {
        "topic": "Programming",
        "events": [
            ("Python Web Programming Bootcamp", "Django, forms, templates and practical web application patterns.", "UQ Advanced Engineering Building"),
            ("Full Stack JavaScript Practice Day", "Frontend, backend and deployment basics for JavaScript developers.", "River City Labs"),
        ],
        "tracks": ["Backend", "Frontend", "Projects"],
        "sessions": [
            ("Django Forms Without Fear", "Build validated forms and keep business rules server-side.", "Alex Rivera"),
            ("Template Architecture for Teams", "Keep templates readable with base layouts and partials.", "Nora White"),
            ("Testing CRUD Workflows", "Write small tests for permissions, forms and POST actions.", "Ben Carter"),
            ("Debugging Web Apps Locally", "Use logs, shell commands and browser tools to find common bugs.", "Priya Shah"),
        ],
    },
    {
        "topic": "Cybersecurity",
        "events": [
            ("Cybersecurity Essentials Forum", "Security fundamentals for small teams and web applications.", "Brisbane Convention Centre"),
            ("Blue Team Monitoring Workshop", "Logging, alerting and incident response exercises for defenders.", "Queensland Cyber Hub"),
        ],
        "tracks": ["Web Security", "Monitoring", "Response"],
        "sessions": [
            ("Password And Session Security", "Understand login, sessions, CSRF and safe logout behaviour.", "Harper Lee"),
            ("Threat Modelling for Web Apps", "Identify likely risks before building complicated controls.", "Daniel Kim"),
            ("Reading Application Logs", "Use logs to find suspicious behaviour and failed requests.", "Amelia Brooks"),
            ("Incident Response Tabletop", "Practice a small team response to a realistic security incident.", "Oscar Wright"),
        ],
    },
    {
        "topic": "Hardware",
        "events": [
            ("Hardware Prototyping Expo", "Microcontrollers, sensors and physical product prototyping.", "UQ Robotics Design Lab"),
            ("IoT Systems Build Day", "A hands-on day for connected devices, gateways and edge systems.", "The Precinct Brisbane"),
        ],
        "tracks": ["Embedded", "Sensors", "Product"],
        "sessions": [
            ("Choosing A Microcontroller", "Compare simple hardware options for prototypes and demos.", "Lucas Brown"),
            ("Sensor Data Collection", "Capture readings cleanly and avoid common wiring mistakes.", "Chloe Martin"),
            ("Prototype Enclosures", "Make hardware prototypes safer and easier to demonstrate.", "Jack Wilson"),
            ("From Breadboard to Demo", "Prepare a prototype for a short technical presentation.", "Emily Davis"),
        ],
    },
    {
        "topic": "Linux",
        "events": [
            ("Linux Systems Administration Day", "Command line, services, logs and deployment fundamentals.", "UQ ITEE Building"),
            ("Open Source Infrastructure Meetup", "Linux servers, open source tooling and maintainable operations.", "Brisbane Open Source Hub"),
        ],
        "tracks": ["Command Line", "Servers", "Operations"],
        "sessions": [
            ("Shell Commands for Developers", "Navigate files, inspect logs and automate simple workflows.", "Sam Johnson"),
            ("Systemd Service Basics", "Run web applications as reliable Linux services.", "Nina Roberts"),
            ("Nginx Reverse Proxy Intro", "Serve a Django app behind Nginx with a simple configuration.", "Thomas Green"),
            ("Static Files on Linux", "Understand collectstatic, permissions and deployment folders.", "Ella Adams"),
        ],
    },
    {
        "topic": "Food And Cooking",
        "events": [
            ("Modern Cooking Skills Festival", "Cooking demos, kitchen workflow and practical food preparation.", "South Bank Culinary Studio"),
            ("Food Startup Tasting Day", "Food business ideas, tasting tables and kitchen operations.", "Howard Smith Wharves"),
        ],
        "tracks": ["Cooking", "Operations", "Business"],
        "sessions": [
            ("Knife Skills And Prep Flow", "Improve speed, safety and consistency in kitchen preparation.", "Chef Luca Rossi"),
            ("Menu Planning for Events", "Plan food service around timing, allergies and guest experience.", "Chef Maya Lin"),
            ("Food Costing Basics", "Estimate portions, waste and margins for small food businesses.", "Grace Evans"),
            ("Tasting Table Feedback", "Collect useful customer feedback during tasting events.", "Henry Scott"),
        ],
    },
    {
        "topic": "Sales And Dropshipping",
        "events": [
            ("Digital Sales Strategy Day", "Funnels, customer discovery and practical sales systems.", "Deloitte Brisbane Office"),
            ("Dropshipping Operations Workshop", "Product research, supplier checks and order operations.", "Brisbane Business Hub"),
        ],
        "tracks": ["Sales", "Ecommerce", "Operations"],
        "sessions": [
            ("Customer Discovery Interviews", "Ask better questions before building or selling a product.", "Mason King"),
            ("Simple Funnel Metrics", "Track conversion, retention and follow-up without complex tooling.", "Isabella Clark"),
            ("Supplier Risk Checks", "Evaluate suppliers before committing to a dropshipping product.", "Leo Hall"),
            ("Handling Refunds And Returns", "Create clear policies and reduce customer support issues.", "Zoe Young"),
        ],
    },
    {
        "topic": "Artificial Intelligence",
        "events": [
            ("Applied AI Product Day", "AI product design, prompt context and responsible implementation.", "UQ Global Change Institute"),
            ("Machine Learning Practice Summit", "Practical ML workflows, evaluation and model-driven features.", "Queensland AI Hub"),
        ],
        "tracks": ["Prompting", "Products", "Evaluation"],
        "sessions": [
            ("Prompt Context from Databases", "Use application data safely to make AI responses useful.", "Dr Casey Morgan"),
            ("AI Feature Boundaries", "Design AI that recommends and guides without unsafe automation.", "Riley Anderson"),
            ("Evaluating AI Outputs", "Check hallucinations, relevance and fallback behaviour.", "Mila Thompson"),
            ("AI UX Patterns", "Design assistant interfaces that feel useful and controlled.", "Kai Mitchell"),
        ],
    },
    {
        "topic": "Robotics",
        "events": [
            ("Autonomous Robotics Expo", "Robotics demos, perception systems and autonomous navigation.", "UQ Robotics Design Lab"),
            ("Robotics For Industry Forum", "Automation, sensors and practical robotics use cases.", "TAFE Queensland Robotics Lab"),
        ],
        "tracks": ["Autonomy", "Perception", "Industry"],
        "sessions": [
            ("Robot Navigation Basics", "Understand path planning and navigation for small robots.", "Aria Cooper"),
            ("Computer Vision for Robots", "Use camera input for object detection and tracking.", "Max Bennett"),
            ("Safety Around Automation", "Plan safe workflows around robotics systems.", "Sarah Jenkins"),
            ("Robot Demo Readiness", "Prepare hardware, scripts and fallbacks for public demos.", "Owen Hughes"),
        ],
    },
    {
        "topic": "Game Development",
        "events": [
            ("Indie Game Development Day", "Game design, prototypes, playtesting and indie release planning.", "Netherworld Brisbane"),
            ("Interactive Media And Games Expo", "Game engines, interactive experiences and creative coding.", "Brisbane Powerhouse"),
        ],
        "tracks": ["Design", "Engineering", "Publishing"],
        "sessions": [
            ("Prototype Game Loops", "Build a playable core loop before adding content.", "Ruby Bennett"),
            ("Game Feel with Small Effects", "Use feedback, timing and audio to improve interaction.", "Finn Parker"),
            ("Playtesting Without Bias", "Collect useful player feedback from small test sessions.", "Hannah Brooks"),
            ("Steam Page Basics", "Prepare store copy, screenshots and release expectations.", "Victor Chen"),
        ],
    },
    {
        "topic": "Business Analytics",
        "events": [
            ("Business Analytics Practice Day", "Dashboards, forecasting and evidence-based decision making.", "PwC Brisbane Office"),
            ("Data Storytelling For Managers", "Turn analysis into clear reports, decisions and presentations.", "State Library of Queensland"),
        ],
        "tracks": ["Dashboards", "Forecasting", "Storytelling"],
        "sessions": [
            ("Dashboard Metrics That Matter", "Choose practical KPIs and avoid noisy reporting.", "Emma Wilson"),
            ("Forecasting for Small Teams", "Use simple methods to make demand and revenue estimates.", "James Taylor"),
            ("Explaining Data to Executives", "Present findings clearly with context and tradeoffs.", "Sophia King"),
            ("Cleaning Messy Business Data", "Prepare spreadsheets and exports for reliable analysis.", "Nathan Moore"),
        ],
    },
]


class Command(BaseCommand):
    help = "Create or update rich DEMO events with tracks and sessions for local testing."

    def handle(self, *args, **options):
        organizer = self.get_or_create_organizer()
        created_events = 0
        updated_events = 0

        for topic_index, group in enumerate(EVENT_GROUPS):
            for event_index, event_data in enumerate(group["events"]):
                event, created = self.create_or_update_event(
                    organizer,
                    topic_index,
                    event_index,
                    group,
                    event_data,
                )
                self.create_tracks_and_sessions(event, group)

                if created:
                    created_events += 1
                else:
                    updated_events += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"DEMO data ready: {created_events} events created, "
                f"{updated_events} events updated."
            )
        )

    def get_or_create_organizer(self):
        User = get_user_model()
        organizer, created = User.objects.get_or_create(
            username="demo.organizer@eventnow.test",
            defaults={
                "email": "demo.organizer@eventnow.test",
                "role": "organizer",
                "first_name": "Demo",
                "last_name": "Organizer",
            },
        )

        if created:
            organizer.set_password(DEMO_PASSWORD)
            organizer.save()

        if organizer.role != "organizer":
            organizer.role = "organizer"
            organizer.save()

        Subscription.objects.get_or_create(user=organizer)
        return organizer

    def create_or_update_event(self, organizer, topic_index, event_index, group, event_data):
        title, description, location = event_data
        demo_title = f"DEMO: {title}"
        event_date = date(2026, 8 + (topic_index // 4), 3 + topic_index)

        if event_index == 1:
            event_date = date(2026, 8 + (topic_index // 4), 17 + topic_index)

        start_time = time(8, 0)
        end_time = time(17, 0)

        event, created = Event.objects.update_or_create(
            title=demo_title,
            defaults={
                "organizer": organizer,
                "description": f"DEMO {group['topic']}: {description}",
                "event_date": event_date,
                "start_time": start_time,
                "end_time": end_time,
                "location": location,
                "is_published": True,
            },
        )
        return event, created

    def create_tracks_and_sessions(self, event, group):
        event.tracks.all().delete()

        slot_groups = [
            [(8, 0, 9, 0), (9, 30, 10, 30), (11, 0, 12, 0), (14, 0, 15, 0)],
            [(8, 30, 9, 30), (10, 0, 11, 0), (12, 30, 13, 30), (15, 0, 16, 0)],
            [(9, 0, 10, 0), (10, 30, 11, 30), (13, 0, 14, 0), (15, 30, 16, 30)],
        ]

        for track_index, track_name in enumerate(group["tracks"]):
            track = Track.objects.create(
                event=event,
                name=track_name,
                description=f"DEMO {group['topic']} track focused on {track_name.lower()}.",
                order=track_index + 1,
            )

            for session_index, session_data in enumerate(group["sessions"]):
                title, description, speaker = session_data
                start_hour, start_minute, end_hour, end_minute = slot_groups[track_index][session_index]
                Session.objects.create(
                    track=track,
                    title=f"{track_name}: {title}",
                    description=f"DEMO session. {description}",
                    speaker_name=speaker,
                    start_time=time(start_hour, start_minute),
                    end_time=time(end_hour, end_minute),
                    capacity=40 + (track_index * 10),
                )
