
# INFS3202/7202 Applied Class 2: Your First Django Project

> Cleaned Markdown version for LLM reference. Obvious extraction errors, typos, and inconsistent examples have been corrected while preserving the instructional content.
Welcome to your first Django Applied Class! This is an exciting step in your web development journey as you begin learning server-side web development with Django.

Django is a powerful, high-level Python web framework that makes it easy to build dynamic, data-driven websites. By the end of this Applied Class, you’ll have a solid foundation in setting up Django and displaying web pages dynamically. Let’s get started!


## What is Django?
Django is a Model-View-Controller (MVC) framework that helps developers build web applications efficiently by following the “Don’t Repeat Yourself” (DRY) principle.

Instead of writing everything from scratch, Django provides built-in tools for handling URLs, processing data, and rendering templates. It’s widely used by developers and companies because it allows you to build scalable and maintainable web applications quickly.


## What You’ll Learn in This Applied Class 🛠️
In this lab, you’ll take your first steps in Django by learning how to:

Set up Django for development on your UQCloud Zone
Display different web pages depending on the URL
Use templates to create a common look and feel across different pages without duplicating HTML code
By the end, you’ll have a working Django project and a better understanding of how it all fits together.


## The Resume Builder Web Application
Throughout the INFS3202/7202 Applied Classes, you’ll be building an exciting web application: Resume Builder! This will be a dynamic web app that allows users to:

Sign up
Create and edit their resumes
Publish their resumes online
By the end of all the Applied Classes, you’ll have a fully functional web app that showcases the power of Django’s server-side capabilities. But don’t worry, we’ll take it step by step!


## Starting Simple: Two Pages with a Shared Layout
In this second Applied Class, we’ll begin by setting up the basic structure of our Resume Builder. Instead of jumping straight into user accounts and database functionality, we’ll start simple by creating:

📄 An Index Page – This will just display a single resume.
📄 An About Page – A page providing information about the Resume Builder.

Both pages will share a common header and footer, so you don’t have to repeat the HTML markup. This will introduce you to Django’s template system, which makes it easy to reuse layouts across multiple pages.

This will set the foundation for the rest of the applied classes, where we’ll add user authentication, form handling, and database interactions. Exciting times ahead! 🚀


## Running Django on Your UQCloud Zone
In the lecture, we covered how to run Django locally on your own machine. However, in this applied class, you’ll be running Django on your UQCloud Zone.

This setup is for development purposes only (not for production!). It allows you to:
✅ Edit files using the online VSCode editor
✅ See changes instantly in your web browser without restarting the server


### Step 1: SSH Login into UQCloud Zone

First, you need to connect to your UQCloud Zone using SSH (Secure Shell). Open a terminal on your local computer and run the following command:


```bash
ssh studentusername@yourid.zones.eait.uq.edu.au
```


#### Tip
You can find your Zones web address and server name here: http://coursemgr.uqcloud.net/infs3202

Replace studentusername with your UQ username.
Replace yourid.zones.eait.uq.edu.au with the specific UQCloud Zone assigned to you.
After entering your password, you’ll be logged into your UQCloud server!


#### Important
If you still have the uwsgi312 service running from Applied Class 1, please disable it:


```bash
sudo webprojctl disable uwsgi312
```


### Step 2: Create a Directory for Your Django Apps

Next, we need to organize our files by creating directories for our Django projects.

Navigate to the /var/www/ directory:


```bash
cd /var/www
```

Now, create a directory to store all your Django apps:


```bash
mkdir djangoapps
```

The mkdir linux command creates a directory/folder.

Then, create a subdirectory for your Resume Builder project:


```bash
cd djangoapps
mkdir resumebuilder
cd resumebuilder
```


#### Tip
You can make a directory and change into it by placing && between the commands:


```bash
mkdir resumebuilder && cd resumebuilder
```


#### Important
We have not created the folder in the var/www/htdocs folder because this maps directly to be served by the Nginx webserver.

Placing application source code directly inside a publicly served directory is not best practice. Anything inside this path can potentially be exposed over HTTP, including source files, configuration files, environment variables, or uploaded content if misconfigured. In production deployments, it is safer to keep application code outside the web root and configure Nginx to proxy requests (e.g., we’ll use Gunicorn) so that only intended static assets are publicly accessible.


### Step 3: Create a Virtual Environment

A virtual environment (or venv) is an isolated environment where you can install Python packages without affecting the system-wide Python installation. This helps keep your project’s dependencies separate and manageable and prevents project version conflicts.

To create a virtual environment named venv, run:


```bash
python3.14 -m venv venv
```

This will create a directory called venv/ inside your project folder, containing everything needed to run Python independently.


### Step 4: Activate the Virtual Environment

Before installing Django, you need to activate the virtual environment so that any packages you install stay within this project.

Run the following command:


```bash
source venv/bin/activate
```

Once activated, your terminal prompt will change to show (venv), indicating that you’re inside the virtual environment. Example:

(venv) studentusername@yourid:~/var/www/djangoapps/resumebuilder$

### Step 5: Install Django

Now that your virtual environment is active, you can install Django using pip, Python’s package manager.

Run the following command:


```bash
pip install django
```


#### 🛠️ What is pip?

```bash
pip is the Python Package Installer. It allows you to install external Python libraries (like Django) and manage dependencies.
```

To confirm Django was installed successfully, run:


```bash
django-admin --version
```

If you see a version number (e.g., 6.0.2), Django is installed and ready to use! 🎉


### Step 6: Deactivating the Virtual Environment

When you’re done working on your Django project, you can exit the virtual environment by running:


```bash
deactivate
```

Your terminal prompt will return to normal, meaning you’re no longer inside the virtual environment.

💡 Remember: Every time you want to install new Python packages or run Django commands, reactivate the virtual environment from within your `/var/www/djangoapps/resumebuilder/` folder using:


```bash
source venv/bin/activate
```


## Creating Your First Django Project
Now that Django is installed, it’s time to create your first Django project!


### Step 1: Activate Your Virtual Environment

Before working with Django, ensure your virtual environment is activated:


```bash
source venv/bin/activate
```

You’ll know it’s active when you see (venv) in your terminal prompt.

### Step 2: Create a Django Project

To create a new Django project, run:


```bash
django-admin startproject resumebuilder
```


#### What is django-admin?

```bash
django-admin is a command-line tool that helps manage Django projects. It allows you to create Django projects. Now, check the directory structure by listing the files:
```


```bash
cd resumebuilder
ls
```

You should see:


```bash
manage.py  resumebuilder
```
🔹 manage.py → A script for running Django commands (starting the server, migrations, etc.).
🔹 resumebuilder/ → The Django project folder (global settings). In this folder you can use the settings.py file to configure your project.


### Step 3: Create a Django App

In Django, an app is a component of a project that handles a specific function. Since we’re building a Resume Builder, let’s create an app to manage resumes.

Run:


```bash
python3.14 manage.py startapp resumeapp
```

Now, list the files again:


```bash
ls
```

You should see:


```bash
manage.py  resumebuilder  resumeapp
```
🔹 manage.py → A script for running Django commands (starting the server, migrations, etc.).
🔹 resumebuilder/ → The Django project folder (global settings).
🔹 resumeapp/ → The new Django app where we’ll include the functionality for our Resume Builder app.


#### Note
A Django project can have multiple apps. The startapp command is used to create each app.


### Step 4: Review Files in VSCode Online

Now, open VSCode Online in UQCloud by going to http://YourZoneURL/vscode and explore the files.


#### Tip
If you have not completed Applied Class 1, please refer to it for instructions on enabling VSCode online. VSCode online also lets you open a terminal, where you can run Linux commands. You don’t need to be connected to a VPN to run commands via the VSCode terminal.


#### resumebuilder/settings.py
This file contains all the configuration settings for your Django project, including:

Installed apps
Middleware (security and request processing)
Database settings
Static files settings

#### Difference Between resumebuilder/ and resumeapp/
A Django project is the overall web application configuration, while Django apps are smaller components within a project that handle specific functionalities.

| Project (`resumebuilder/`) | App (`resumeapp/`) |
|---|---|
| Manages global settings | Handles a specific feature, such as resumes |
| Contains `settings.py`, `urls.py`, and `wsgi.py` | Contains models, views, and templates |
💡 Think of it like this: The project is the whole website, and the app is like a specific section of that website. You can have multiple apps in one project!


## Creating a “Hello, World!” Page
Now that we have our Django project and app folders set up, let’s display our first web page: a simple “Hello, World!” message! 🎉


### Step 1: Allow Requests in settings.py and add the resumeapp to INSTALLED_APPS

Django has a security feature that restricts which hosts can serve your application. To allow your UQCloud server to host your Django project, edit resumebuilder/settings.py and update the ALLOWED_HOSTS list:


```python
ALLOWED_HOSTS = ["yourUQCloudDomain"]
```

🔹 Replace “yourUQCloudURL” with yourcode.uqcloud.net which is your own UQCloud server domain.
🔹 Remember ALLOWED_HOSTS is a Python list and domains must be placed within quotation marks. 🔹 You don’t need to include “http://”.

This allows Django to only accept requests from your cloud instance URL and is a security feature.

Add the resumeapp to the INSTALLED_APPS list.


```python
INSTALLED_APPS = [
```
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'resumeapp'

```bash
]
```


### Step 2: Define Project-Level URLs

Now, let’s configure URL routing so that Django knows what to serve when a user visits a specific URL.

Edit resumebuilder/urls.py and replace its contents with the following:


```python
from django.contrib import admin
from django.urls import include, path
```


```python
urlpatterns = [
    path("resumebuilder/", include("resumeapp.urls")),
    path("resumebuilder/admin/", admin.site.urls),
]
```


#### 📌 Why Prefix the Path?
Since we may have multiple Django applications deployed on your UQCloud Zone (i.e. ResumeBuilder, built in the Applied Classes and your Assessment Project), we are prefixing all URLs with "resumebuilder/" to allow us to map different URL paths in Nginx to different Django apps.

This helps prevent URL conflicts when more apps are added later. When you work on your own Project Assessment Item, you’ll need to create a new path for the app.


### Step 3: Define App-Level URLs

To keep our code organised, each Django app will have its own URL configuration. Create a new file inside resumeapp/ called urls.py, and add the following code:


```python
from django.urls import path
from . import views
```


```python
urlpatterns = [
    path("", views.index, name="index"),
]
```


#### What’s Happening Here?

This file maps URLs to views inside the resumeapp.
The empty "" path means this view will be served when users visit /resumebuilder/.
The index view (which we will define next) will handle this request.
Django paths can do much more than just mapping a static path to a view - as you progress through the Applied Classes and this course you’ll learn to match dynamic URL patterns with path converters to views. Refer to the Django documentation for more info: https://docs.djangoproject.com/en/5.1/topics/http/urls/


### Step 4: Create the “Hello, World!” View

Now, let’s define the function that will handle requests and return a response.

Open resumeapp/views.py and add the following code:


```python
from django.shortcuts import render
from django.http import HttpResponse
```


```python
def index(request):
    return HttpResponse("Hello, world. You're at the index view from your Django App.")
```


#### Breaking It Down:

index(request): This function takes an HTTP request as input.
HttpResponse("Hello, world. ..."): This sends back a simple text response to the browser.

## Configuring Django to Run as a Gunicorn Service and Proxy Passing to Nginx to Serve the Development Version of Your App
This setup allows you to:

Keep your Django development server running even after closing the terminal.
Access your Django app through your UQCloud Zone URL.
Instantly see changes in your browser after editing in VSCode.

### Step 1: Create a Gunicorn Service

Gunicorn (Green Unicorn) is a lightweight WSGI HTTP server for running Python web applications in production. Instead of using Django’s built-in development server, Gunicorn loads your Django project via its wsgi.py entry point and serves it on a specified interface and port, such as 127.0.0.1:8001. For example, running gunicorn myproject.wsgi:application –bind 127.0.0.1:8001 starts Django listening locally on port 8001, where it can then be reverse-proxied by a web server like Nginx. This separation provides better performance, process management, and reliability compared to the built-in development server.

With your virtual environment activated install Gunicorn:


```bash
pip install gunicorn
```

You need to create a Gunicorn service called resumebuilder.service. The resumebuilder.service file is a systemd unit file that defines how your Django application is run as a background service on Ubuntu. It tells the operating system how to start, stop, and automatically restart Gunicorn, which in turn runs your Django app. You can use either nano or vim:


```bash
sudo nano /etc/systemd/system/resumebuilder.service
```


#### Warning
On Windows, you may experience issues such as crashing when running nano. If this occurs please use Vim.


#### Warning
While you can run commands from the VS Code Online terminal on your UQ Cloud Zone, it is not recommended that you use either nano or vim from within the VS Code Online terminal. The main reason for this is that sometimes it jumbles lines when you paste text in and save it.

Copy the following config into the resumebuilder.service file:


```ini
[Unit]
Description=Gunicorn for Django resumebuilder
After=network.target
```


```ini
[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/djangoapps/resumebuilder/resumebuilder
```


```ini
ExecStart=/var/www/djangoapps/resumebuilder/venv/bin/gunicorn \
```
          --reload \
          --workers 1 \
          --bind 127.0.0.1:8001 \
          resumebuilder.wsgi:application


```ini
Restart=always
```


```ini
[Install]
WantedBy=multi-user.target
```


#### Tip
The --reload flag is used in development and reloads your Django project when a code change is made. This is known as hot reloading and greatly improves developer productivity because you can preview your app after you make changes.


#### Tip
💡 How to Save in Nano

Press Ctrl + X to exit.
Press Y to confirm changes.
Press Enter to save and close the file.
Run these commands to create the service.


```bash
sudo systemctl daemon-reload
sudo systemctl start resumebuilder
sudo systemctl enable resumebuilder
```


### Step 2: Configure Nginx

Let’s configure Nginx as a reverse proxy to serve the Django development webserver for your application.

We need to tell Nginx to forward requests to Django.

Open the Nginx configuration file using either nano or vim:


```bash
sudo nano /etc/nginx/sites-enabled/https-site
```


#### Warning
On Windows, you may experience issues such as crashing when running nano. If this occurs please use Vim.

Add the following before the last }:


```nginx
location /resumebuilder/ {
    proxy_pass http://127.0.0.1:8001;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_redirect off;
}
```


### Step 3: Check for Nginx Configuration Errors

Before restarting Nginx, verify that the configuration is correct:


```bash
sudo nginx -t
```

If successful, you should see:


```bash
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
```

### Step 4: Restart Nginx

Now, restart Nginx to apply the changes:


```bash
sudo systemctl restart nginx
```


### Step 5: View Your Django App in a Web Browser

Now, open your browser and go to: https://yourZoneURL/resumebuilder

🚀 You should see the “Hello, world!” message from Django! 🎉


#### Tip
If you receive a File Not Found or Internal Server Error please review the Nginx and Gunicorn logs and try and identify the issue.

Nginx Error logs:

```bash
sudo tail -n 50 /var/log/nginx/error.log
```
Nginx Access logs:

```bash
sudo tail -n 50 /var/log/nginx/access.log
```
Gunicorn logs:

```bash
sudo journalctl -u resumebuilder.service --no-pager -l
```
If you make changes to your Gunicorn Service File, you need to run:


```bash
sudo systemctl restart resumebuilder
sudo systemctl restart nginx
```

### Step 6: Edit Your View and See Changes Instantly

Now let’s modify the Hello, World! message.

Open resumeapp/views.py in VSCode Online and update the index() function:


```python
def index(request):
    return HttpResponse("Hello, INFS3202/7202 students! You've successfully configured Nginx! 🎉")
```

Save the file and refresh your browser. ✨ Your new message should appear instantly! No need to restart the server! 🎯


## Views and Templates in Django
Now that your Django app is running, let’s improve how we render web pages! 🚀

So far, we’ve used plain text for our response. That’s not practical for a real website. Instead, we’ll:

Render HTML directly in the view.
Move the HTML into a separate template file.
Pass dynamic data (like a resume title) into the template.

### Step 1: Render HTML in a Django View

Instead of just returning text, let’s return a full HTML page from the index view.

Edit resumeapp/views.py and update the index() function:


```python
from django.shortcuts import render
from django.http import HttpResponse
```


```python
def index(request):
    return HttpResponse("""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Resume Builder</title>
        </head>
        <body>
            <h1>Welcome to the Resume Builder!</h1>
            <p>This is a simple Django-powered web page.</p>
        </body>
        </html>
```
    """)

Save the file, then refresh your browser at: https://yoururl/resumebuilder

🚀 You should now see an HTML page instead of plain text! 🎉


### Step 2: Move HTML to a Template File

Editing HTML inside a Python string is messy and hard to maintain. Instead, Django lets us use templates—separate HTML files that Django renders dynamically.

Create a templates folder inside your resumeapp folder. You can create this folder using either VSCode online or the mkdir Linux command.

Inside templates/, create a new HTML file called resume.html.

Add the following HTML to resume.html.


```html
<!DOCTYPE html>
<html>
<head>
    <title>Resume Builder</title>
</head>
<body>
    <h1>Welcome to the Resume Builder!</h1>
    <p>This page is now using a Django template!</p>
</body>
</html>
```


### Step 3: Render the Template from the View

Now, update resumeapp/views.py to use Django’s render() function:


```python
from django.shortcuts import render
```


```python
def index(request):
    return render(request, "resume.html")
```

Refresh your browser, and the page should still display correctly! 🎉


### Step 4: Pass Dynamic Data into the Template

Now, let’s make our page dynamic by passing data from the view into the template.

Update the index() function in views.py.


```python
from django.shortcuts import render
```


```python
def index(request):
```
    context = {"title": "Liz Chen's Resume"}

```bash
    return render(request, "resume.html", context)
```

The context dictionary contains variables we can use in the template.

Modify resume.html to display the title dynamically.


```html
<!DOCTYPE html>
<html>
<head>
    <title>{{ title }}</title>
</head>
<body>
    <h1>{{ title }}</h1>
    <p>This page is now using a Django template!</p>
</body>
</html>
```

Save the file, then refresh your browser.

🚀 Now the page displays the title dynamically! 🎉

When rendering a template, Django views pass data to the template through a dictionary called the context. The expression `{{ title }}` instructs Django to look into the context dictionary for a key named "title". Django then replaces `{{ title }}` with the corresponding value from that context.


## 🎨 Creating a Base Template
We’ve made good progress but we don’t want to repeat the whole HTML layout structure in each template file. The solution is to use a base template and share this across our site's other HTML templates.

A base template allows us to:

Define a common layout (e.g., header, footer, styling).
Prevent code duplication across multiple pages.
Make it easy to add new pages with a consistent look and feel.
We will now create a website with 2 pages (home and about) and both of these pages will be the HTML layout from a base shared template file.


### Step 1: Create a Base Template

Inside your resumeapp/templates/ folder, create a new file called base.html

Now, add the following HTML to the file:


```html
<!DOCTYPE html>
<html>
<head>
    <title>ResumeBuilder</title>
    <link rel="stylesheet" href="https://cdn.simplecss.org/simple.min.css">
```


```html
</head>
<body>
    <header>
        <h1>Resume Builder</h1>
        <nav>
            <a href="{% url 'index' %}">Home</a>
            <a href="{% url 'about' %}">About</a>
        </nav>
    </header>
```


```html
    <main>
```
        <h2>{% block title %}Your Resume{% endblock %}</h2>

```html
        {% block content %}{% endblock %}
    </main>
```


```html
    <footer>
        <p>&copy; 2026 Resume Builder</p>
    </footer>
</body>
</html>
```

This template defines:

A header with navigation links.
A footer to keep styling consistent.
Two {% block %} sections for dynamic content.
📌 {% block title %} allows pages to define a custom title.
📌 {% block content %} allows pages to insert unique content.


### Step 2: Make resume.html Inherit from base.html

Now, update resume.html to extend the base template. You then only need to include content for each named block:


```html
{% extends "base.html" %}
```


```html
{% block title %}{{ title }}{% endblock %}
```


```html
{% block content %}
```
  <h3>Qualifications</h3>
  <!-- Qualifications content will go here -->

```html
  <ul>
      <li><strong>Bachelor of Science in Computer Science</strong> - <em>University of Example, 2015-2019</em></li>
      <li><strong>Master of Science in Web Development</strong> - <em>Technology Institute, 2019-2021</em></li>
      <li><strong>Certified Web Designer</strong> - <em>Design Academy, 2021</em></li>
  </ul>
{% endblock %}
```


#### What’s Happening Here?

✅ {% extends "base.html" %} tells Django to use the base template.
✅ {% block title %} customizes the page title.
✅ {% block content %} inserts page-specific content inside <main>.

Django’s base templates use blocks, which act like slots where child templates can insert content. This makes it easy to maintain a consistent structure across multiple pages while allowing flexibility for each page to define its own content.

Think of a base template like a mold for a website, where each page just needs to fill in the blanks (slots) without redefining everything!

In a base template, we define block sections that child templates can override e.g. {% block title %}...{% endblock %} defines a slot where child templates can insert a custom page title.

A child template only needs to extend the base template and fill in the blocks with its own content. e.g. {% block title %}Wei Chen's Resume{% endblock %}


### Step 3: Add an “About” Page

Let’s add an About page to practice using our base template!

Update resumeapp/urls.py to include the About page URL.


```python
from django.urls import path
from . import views
```


```python
urlpatterns = [
    path("", views.index, name="index"),
    path("about/", views.about, name="about"),
]
```

Create a new view for the About page in views.py.


```python
def about(request):
    return render(request, "about.html")
```

Create the about.html template and extend base.html.


```html
{% extends "base.html" %}
```


```html
{% block title %}About Resume Builder{% endblock %}
```


```html
{% block content %}
    <p>This is a simple Django web app to help users create and publish resumes.</p>
{% endblock %}
```


### Step 4: Preview in Browser

Now, refresh your browser at: https://yourUQCloudURL/resumebuilder

🎉 You should see the new structured page with a header and footer!

Navigate to the About page. You should see that the About page reuses the header and footer!


## Templating in Django
Now that we have a base template and structured pages, let’s explore templating in Django! 🚀

Django’s built-in template engine that allows us to:

Use variables in templates.
Add loops and conditionals to render dynamic content.
Format and manipulate data directly in HTML.
Let’s see how it works! 🎯


## Django Template Syntax Reference
Here are some commonly used templating features:

| Feature | Syntax | Example |
|---|---|---|
| Variables | `{{ variable }}` | `{{ name }}` → displays “Liz Chen” |
| If condition | `{% if condition %} ... {% endif %}` | `{% if is_student %} Welcome! {% endif %}` |
| For loop | `{% for item in list %} ... {% endfor %}` | `{% for edu in education %}<p>{{ edu }}</p>{% endfor %}` |
| Temporary variable | `{% with message="Hello" %} ... {% endwith %}` | `{% with message="Hello" %}{{ message }}{% endwith %}` |
| Filters | `{{ variable|filter }}` | `{{ name|upper }}` → converts to uppercase |
For a full list of templating syntax, please refer to the Django Templating documentation.


### Step 1: Pass Data from View to Template

Let’s pass dynamic resume data to the template to include a dictionary with a name and a list of completed education qualifications.

Update the index() function in resumeapp/views.py:


```python
from django.shortcuts import render
```


```python
def index(request):
```
    context = {
        "name": "Liz Chen",
        "education": ["Bachelor of Computer Science", "Master of Data Science"],

```bash
    }
    return render(request, "resume.html", context)
```


```python
def about(request):
    return render(request, "about.html")
```


#### What’s Happening Here?

The context dictionary contains:
- "name" → A string value.
- "education" → A list of degrees.
- Django passes this data to the template for rendering.


### Step 2: Display Dynamic Data in resume.html

Now, let’s edit resume.html to display this information dynamically.


```html
{% extends "base.html" %}
```


```html
{% block title %}{{ name }}'s Resume{% endblock %}
```


```html
{% block content %}
```
    <h3>Qualifications</h3>

```html
    <ul>
        {% for degree in education %}
            <li>{{ degree }}</li>
        {% endfor %}
    </ul>
{% endblock %}
```

Breaking it Down:

✅ `{{ name }}` → Displays the resume owner’s name.
✅ {% for degree in education %} ... {% endfor %} → Loops through the education list and displays each item as a <li>.


### Step 3: View in Browser

Refresh your browser at: https://yoururl/resumebuilder/. Validate that the template has rendered with your name and the list of educational qualifications.


## Test Your Understanding
Now that you’ve learned the basics of templating, try to enhance your resume template using more features! 🚀

Use an if statement

Show a message like "Currently a student!" if an is_student variable is True.

Use a for loop with conditionals

Highlight a degree if it contains "Master".


```html
{% for degree in education %}
    {% if "Master" in degree %}
        <li><strong>{{ degree }}</strong></li>
    {% else %}
        <li>{{ degree }}</li>
    {% endif %}
{% endfor %}
```

Use filters to format text

Display the name in uppercase: `{{ name|upper }}`

Show the total number of education entries: `{{ education|length }}`

Make the Copyright year dynamic.

Try out these features and experiment with your resume template! 🚀


## 🌟 Setting Up Another Django Project for Your Web Project Assessment
For your Web Project Assessment, you’ll need to create an additional Django project and Gunicorn service. 🎯 You can use the same process outlined in this applied class, but there are three key adjustments you’ll need to make:


### Step 1: Choose a Different URL Path

When creating your new project, select a different URL path based on your project choice. For example, if your new project is called EventsNow, you might choose:

/eventsnow

Make sure this path matches throughout your project’s URLs and Nginx configurations. You will need to create the Django project and app, using the commands you were taught in this Applied Class.


### Step 2: Run Django on a Different Port

Since your ResumeBuilder application is already running on port 8001, you’ll need to choose another port (e.g., 8002) for your new Gunicorn Service. You will need to update paths in your service file.


### Step 3: Update Nginx Configuration to Proxy Pass

Finally, you’ll need to update your Nginx configuration to proxy pass requests to your new port. Here’s how you’d configure the Nginx server block:


```nginx
location /eventsnow/ {
    proxy_pass http://127.0.0.1:8002;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_redirect off;
}
```

This setup will forward incoming requests from the `/eventsnow/` URL path to your Django app running on port 8002.


#### Tip
Remember: After making changes to Nginx, reload the service:


```bash
sudo systemctl restart nginx
```


## 🎉 Summary
You’ve made great progress in this Applied Class!

Set up Django on your UQCloud Zone
Created dynamic views with Python logic
Used templates to display dynamic content
You’re well on your way to becoming a Django web developer!


## In the Next Applied Class
In the next Applied Class, you’ll take your Django skills to the next level by learning how to work with databases in Django!