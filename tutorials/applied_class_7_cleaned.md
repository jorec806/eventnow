# INFS3202/7202 Applied Class 7: Incorporating GenAI

Integrating Generative AI (GenAI) features into web applications is becoming not only advantageous but essential. With advancements in technology, adding smart or intelligent functionality to your web services has become easier than ever. This leap forward is largely thanks to Large Language Models (LLMs), which are readily accessible through simple API calls, although sometimes at a cost. What once seemed impossible or required complex coding can now be accomplished with straightforward text instructions, known as prompts.

As a result, a growing number of web applications are beginning to harness the power of GenAI, transforming user experiences in ways previously unimaginable. However, as we embrace these capabilities, it is crucial to practice Responsible AI. This means giving careful consideration to ethics and data privacy to ensure that applications benefit users safely and fairly.

In this lab, you will significantly enhance the functionality of the Resume Builder application by integrating GenAI to:

- **Suggest alternative resume bios:** Use an LLM to dynamically generate a variety of intelligent and tailored resume bios. This feature allows users to choose the summary that best showcases their professional background and skills for specific job applications.
- **Build an interview coach chatbot (optional):** Use an LLM to create a chatbot that helps a user prepare for an interview.

In this updated version of the lab, we will use Django partial templates and HTMX to create a more seamless user experience, where interactions happen inline without full page reloads.

> **Figure placeholder:** Resume Bio Recommendations screen.
>
> **Figure placeholder:** Interview Coach Chatbot screen.

---

## API Keys for OpenAI GPT-5.4-mini

An API key is provided for use in the lab and for your assessment project. You will find the API key that gives you access to the OpenAI `gpt-5.4-mini`, `gpt-5.4-nano`, and `text-embedding-3-small` models in the Course My Grades section, in the **LLM API Key** column.

> **Warning**
>
> There is no need for a paid subscription for LLM API access. If you require access to a more powerful LLM model, email the Course Coordinator.

---

## User Interface Building Techniques

Up to this point in the course, we have only concentrated on the full rendering of HTML web pages using a server-side web framework. Each time we click a link or button, the whole page is rendered and loaded by the browser. We do not always want this, especially when only one section of the page needs to be updated.

In this Applied Class, you will learn to use two technologies to re-render only sections of a page. This functionality is required to seamlessly integrate GenAI functionality into a web application.

---

## HTMX: New HTML Attributes to Trigger and Target Server Responses

HTMX is a lightweight JavaScript library that lets you build modern, interactive web interfaces using HTML attributes instead of writing JavaScript. With HTMX, you can make server requests and replace page content with the HTML received.

Instead of writing JavaScript `fetch()` calls and manually updating the DOM, you add attributes like `hx-post`, `hx-target`, and `hx-swap` to your HTML elements. HTMX handles the rest. Using HTMX removes the need to write a lot of JavaScript code, such as `fetch()`, JSON parsing, or manual DOM manipulation.

### Key HTMX Attributes

| Attribute | What it does | Example |
|---|---|---|
| `hx-post` | Sends a POST request to the given URL. | `hx-post="/suggest_bio/1/"` |
| `hx-get` | Sends a GET request to the given URL. | `hx-get="/messages/"` |
| `hx-target` | Specifies which element to update with the response. | `hx-target="#bio-suggestions"` |
| `hx-swap` | Defines how to insert the response HTML, such as `innerHTML`, `outerHTML`, or `beforeend`. | `hx-swap="innerHTML"` |
| `hx-indicator` | Shows or hides a loading indicator during the request. | `hx-indicator="#spinner"` |
| `hx-trigger` | Defines when to trigger the request, such as `click`, `load`, or `submit`. | `hx-trigger="load"` |
| `hx-vals` | Sends extra values with the request. | `hx-vals='{"key": "value"}'` |

---

## What Are Django Partial Templates?

A partial template is a small, reusable HTML fragment that represents just one section of a page, not a full page. Django template tags can be used inside partial templates.

In Django, we can create partial templates as separate files prefixed with an underscore, such as `_bio_section.html`, and include them in full-page templates using `{% include %}`.

When paired with HTMX, partial templates become powerful: Django views can return only a partial template, and HTMX swaps that HTML fragment into the correct place on the page without a full page reload.

### Pattern

1. Define a partial template: `templates/partials/_bio_section.html`.
2. Include it in the full page: `{% include "partials/_bio_section.html" %}`.
3. Create a view that renders a partial template.
4. HTMX requests return only the partial from the view.
5. HTMX swaps the partial into the target element on the page.

---

## Installing Dependencies

Additional Python dependencies are needed for this Applied Class. Follow the commands below to install them.

```bash
cd /var/www/djangoapps/resumebuilder
python3.14 -m venv venv
source venv/bin/activate
pip install langchain langchain-openai python-dotenv django-htmx pydantic markdown
```

---

# Adding a Resume Bio Rewriter/Recommender

To enhance the Resume Builder application with GenAI capabilities, we will implement a feature that suggests alternative resume bio statements. This will allow users to improve how they describe themselves to prospective employers using LLM-powered recommendations.

We will use the LangChain library to make LLM calls and get the LLM to return structured JSON data that we can process.

You will:

- Include a Bio section on the resume page.
- Add a **Suggest Alternatives** button that uses HTMX.
- Call a `gpt-5.4-mini` model using LangChain to generate alternative summaries.
- Display alternatives inline without a page reload using HTMX.
- Let the user select one suggestion and update their resume inline.

---

## Step 1: Add a Bio Field to Your Model

You can skip this step if you already added the `bio` field in a challenge activity in a prior Applied Class.

Update your `UserDetail` model to include a `bio` field:

```python
class UserDetail(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    firstname = models.CharField(max_length=100)
    surname = models.CharField(max_length=100)
    mobileno = models.CharField(max_length=15, blank=True, null=True)
    bio = models.TextField(blank=False, default="Novice Django Developer but building unique portfolio")

    def __str__(self):
        return f"Details for {self.user.username}"
```

Then make and apply migrations to add the field to the database:

```bash
cd /var/www/djangoapps/resumebuilder/resumebuilder
python manage.py makemigrations
python manage.py migrate
```

---

## Step 2: Configure Your Project for HTMX

First, add `django_htmx` to your installed apps and middleware in `settings.py`:

```python
INSTALLED_APPS = [
    # ... existing apps ...
    'django_htmx',
    'resumeapp',
]
```

```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django_htmx.middleware.HtmxMiddleware',  # Add after CommonMiddleware
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
```

The `HtmxMiddleware` adds a `request.htmx` attribute to every request. You can use this to detect whether a request came from HTMX.

Next, update `base.html` to include the HTMX library and set up CSRF token handling. Add the HTMX script after Bootstrap’s JavaScript, and add `hx-headers` to the `<body>` tag:

```html
<body hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'>
  <!-- ... your existing content ... -->

  <!-- ... before the closing body tag ... -->
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/js/bootstrap.bundle.min.js" integrity="sha384-FKyoEForCGlyvwx9Hj09JcYn3nv7wiPVlz7YYwJrWVcXK/BmnVDxM+D2scQbITxI" crossorigin="anonymous"></script>
  <script src="https://unpkg.com/htmx.org@2.0.8"></script>
</body>
```

The `hx-headers` attribute on `<body>` automatically includes the CSRF token with every HTMX request, so there is no need to manually add it to each form.

---

## Step 3: Add Your OpenAI API Key Using `.env`

Instead of hardcoding your API key in `settings.py`, use a `.env` file with `python-dotenv` for better security.

Create a `.env` file in your project root, in the same directory as `manage.py`:

```env
OPENAI_API_KEY=your-openai-key-here
```

In `settings.py`, add this at the top:

```python
from dotenv import load_dotenv
import os

load_dotenv()
```

At the bottom of `settings.py`, add:

```python
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
```

> **Warning**
>
> Never commit your `.env` file or actual API key to a public GitHub repository. Add `.env` to your `.gitignore` file. If the API key is made public, OpenAI may block the key.

---

## Step 4: Add URLs for Suggesting and Selecting Alternate Bios

Add the new paths to `resumeapp/urls.py`:

```python
path("suggest_bio/<int:user_id>/", views.suggest_bio, name="suggest_bio"),
path("select_bio/<int:user_id>/", views.select_bio, name="select_bio"),
```

---

## Step 5: Create Template Partials

This is where HTMX and template partials really shine. Instead of creating a full separate page for bio suggestions, we create small HTML fragments that HTMX swaps into the page.

Create a `partials/` directory inside your `templates/` folder:

```bash
mkdir -p resumeapp/templates/partials
```

Create `templates/partials/_bio_section.html`. This is the bio display with the suggest button:

```html
<div id="bio-section">
  <h4>About Me</h4>
  <blockquote class="blockquote">
    <p class="mb-0">{{ bio|default:"No bio yet." }}</p>
  </blockquote>
  <button class="btn btn-primary btn-sm"
          hx-post="{% url 'suggest_bio' user_id=user_id %}"
          hx-target="#bio-suggestions"
          hx-swap="innerHTML"
          hx-indicator="#bio-spinner">
    <i class="bi bi-stars"></i> Suggest Alternatives
  </button>
  <span id="bio-spinner" class="htmx-indicator">
    <span class="spinner-border spinner-border-sm" role="status"></span>
    Generating suggestions...
  </span>
  <div id="bio-suggestions" class="mt-3"></div>
</div>
```

How it works:

- The button has `hx-post`. When clicked, HTMX sends a POST request to the `suggest_bio` URL.
- `hx-target="#bio-suggestions"` inserts the response HTML into the `#bio-suggestions` div.
- `hx-swap="innerHTML"` replaces the content inside the target div.
- `hx-indicator="#bio-spinner"` shows the spinner while the request is in progress.

Create `templates/partials/_bio_suggestions.html`. This displays the LLM-generated alternatives:

```html
<div class="list-group">
  {% for suggestion in suggestions %}
    <div class="list-group-item d-flex justify-content-between align-items-start">
      <div class="me-3 flex-grow-1">{{ suggestion }}</div>
      <form hx-post="{% url 'select_bio' user_id=user_id %}"
            hx-target="#bio-section"
            hx-swap="outerHTML">
        <input type="hidden" name="newbio" value="{{ suggestion }}">
        <button type="submit" class="btn btn-success btn-sm text-nowrap">
          <i class="bi bi-check-lg"></i> Select
        </button>
      </form>
    </div>
  {% empty %}
    <div class="list-group-item text-danger">No suggestions could be generated. Please try again.</div>
  {% endfor %}
</div>
```

How it works:

- Each suggestion has a form with `hx-post` that sends the selected bio to `select_bio`.
- The selected bio is sent via a hidden input field.
- `hx-target="#bio-section"` and `hx-swap="outerHTML"` replace the entire bio section with the updated version.
- The user sees the new bio immediately without a page reload.

---

## Step 6: Update the Resume Template

Update `resume.html` to include the bio partial and a link to the chatbot:

```django
{% extends "base.html" %}

{% block title %}{{ name }}'s Resume{% endblock %}

{% block content %}
<section class="py-5">
  <div class="container">
    <h2 class="mb-4">{{ name }}'s Resume</h2>

    <div class="mb-4">
      {% include "partials/_bio_section.html" %}
    </div>

    <p><strong><i class="bi bi-phone"></i> Mobile:</strong> {{ mobileno }}</p>

    <h3 class="mt-4"><i class="bi bi-mortarboard"></i> Qualifications</h3>
    <ul class="list-group list-group-flush mb-4">
      {% for qualification in qualifications %}
        <li class="list-group-item">{{ qualification.title }} from {{ qualification.university }} ({{ qualification.date_completed }})</li>
      {% empty %}
        <li class="list-group-item text-muted">No qualifications found.</li>
      {% endfor %}
    </ul>

    <h3><i class="bi bi-briefcase"></i> Work Experience</h3>
    <ul class="list-group list-group-flush">
      {% for job in work_experience %}
        <li class="list-group-item">
          <strong>{{ job.job_title }}</strong> at {{ job.company }}
          <br><small class="text-muted">{{ job.start_date }} - {{ job.end_date|default:"Present" }}</small>
          {% if job.description %}<br>{{ job.description }}{% endif %}
        </li>
      {% empty %}
        <li class="list-group-item text-muted">No work experience found.</li>
      {% endfor %}
    </ul>
  </div>
</section>
{% endblock %}
```

The key line is:

```django
{% include "partials/_bio_section.html" %}
```

This embeds the bio partial into the full page. When HTMX later replaces the bio section, only that fragment changes.

Update the `myresume` view in `views.py` to include the `bio` and `user_id` fields:

```python
def myresume(request):
    user_details = get_object_or_404(UserDetail, id=1)  # Hardcoded user ID for this lab
    qualifications = Qualification.objects.filter(user=user_details)
    work_experience = WorkExperience.objects.filter(user=user_details)

    context = {
        "name": f"{user_details.firstname} {user_details.surname}",
        "mobileno": user_details.mobileno,
        "qualifications": qualifications,
        "work_experience": work_experience,
        "bio": user_details.bio,
        "user_id": user_details.id,
    }
    return render(request, "resume.html", context)
```

> **Tip**
>
> This lab uses a hardcoded user ID (`id=1`) for simplicity. In a future Applied Class, you will connect this to Django’s authentication system and use the logged-in user’s ID.

---

## Step 7: Write the LangChain-Powered View to Suggest Alternatives

We will use LangChain with a Pydantic schema and `JsonOutputParser` to ensure we get a well-formed, structured list of alternative summaries. Receiving structured JSON makes it easier to pass the data to a template for display.

Place these imports and the Pydantic class in `views.py`:

```python
from typing import List
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from django.conf import settings
import markdown
from django.utils.safestring import mark_safe

class BioSuggestions(BaseModel):
    suggestions: List[str] = Field(description="List of improved resume bio alternatives")
```

Add the `suggest_bio` view in `views.py`. This view returns a partial template, just the HTML fragment for the suggestions list, not a full page:

```python
def suggest_bio(request, user_id):
    user_detail = get_object_or_404(UserDetail, id=user_id)
    bio = user_detail.bio or "Experienced professional in the tech industry."

    parser = JsonOutputParser(pydantic_object=BioSuggestions)

    prompt = PromptTemplate(
        template=(
            "You are a professional resume writer.\n"
            "Rewrite the following summary to improve its impact and clarity. "
            "Provide 5 alternative versions.\n\n"
            "{format_instructions}\n\n"
            "Bio: {bio}"
        ),
        input_variables=["bio"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )

    llm = ChatOpenAI(
        api_key=settings.OPENAI_API_KEY,
        model="gpt-5.4-mini",
        temperature=0.7,
    )
    chain = prompt | llm | parser

    try:
        result = chain.invoke({"bio": bio})
        suggestions = result["suggestions"]
    except Exception:
        suggestions = []

    return render(request, "partials/_bio_suggestions.html", {
        "suggestions": suggestions,
        "user_id": user_detail.id,
    })
```

> **Important**
>
> Key difference from traditional Django views: this view returns a partial HTML fragment (`_bio_suggestions.html`), not a full page. HTMX inserts this fragment into the `#bio-suggestions` div on the existing page. This is the core pattern of HTMX + Django: views return HTML fragments, not full pages or JSON.

### Why Structured Output?

- You control the format the model returns, avoiding messy string parsing.
- Pydantic catches bad responses early.
- You can validate and type-check suggestions for safety and UX.
- Future extensions, such as adding a rating to each suggestion, become easier.

---

## Step 8: Save the Selected Bio

Add the `select_bio` view in `views.py`. This view saves the selected bio and returns the updated bio section partial:

```python
def select_bio(request, user_id):
    new_bio = request.POST.get("newbio")
    user_detail = get_object_or_404(UserDetail, id=user_id)
    user_detail.bio = new_bio
    user_detail.save()

    return render(request, "partials/_bio_section.html", {
        "bio": user_detail.bio,
        "user_id": user_detail.id,
    })
```

---

## Step 9: Try It Out

Make sure your Django webserver is running and go to:

```text
https://yourUQCloudURL/resumebuilder/myresume
```

Click the **Suggest Alternatives** button. You will see a spinner while the LLM generates suggestions, then the alternatives appear inline below the button. Select one and watch the bio update instantly, all without a page reload.

Congratulations! You have added GenAI functionality to the Resume Builder web application and used LangChain, HTMX, and Django partial templates.

---

# Adding an Interview Coach Chatbot (Optional Challenge)

To enhance your Django Resume Builder app, you will add a mock interview chatbot powered by `gpt-5.4-mini` via LangChain. This chatbot mimics an interview scenario: it reads the user’s bio, asks relevant questions, and gives feedback.

Using HTMX, the chat feels real-time, with messages appearing inline without full page reloads and without requiring custom JavaScript code.

LangChain is a framework that simplifies working with Large Language Models (LLMs) by letting you build modular, chainable components like prompts, output parsers, and memory. Instead of writing raw prompt logic and API calls, LangChain lets you create reusable chains that connect your model, prompt templates, and input/output handling. This makes it easier to structure conversations, enforce formatting, and manage context for chatbots.

This section gives you experience with:

- LangChain + OpenAI model orchestration.
- HTMX for real-time chat interactions.
- Server-side chat history management using Django sessions.
- Safe and secure backend/frontend separation.

---

## Overview of Architecture

| Part | What it does |
|---|---|
| HTMX client | Handles form submission and injects bot/user messages into the chat area without JavaScript. |
| Django views | Receive user messages, call `gpt-5.4-mini` via LangChain, and return HTML partials. |
| Django sessions | Store chat history server-side so the LLM maintains interview context. |

---

## Step 1: Add Chatbot URLs

Add these new routes to `urls.py`:

```python
path("chatui/<int:user_id>/", views.chatui, name="chatui"),
path("chatbot/", views.chatbot, name="chatbot"),
path("chatbot_init/", views.chatbot_init, name="chatbot_init"),
```

Routes:

- `/chatui/1/`: Shows the chatbot UI.
- `/chatbot/`: Accepts a user message via POST and responds with HTML containing both the user message and bot reply.
- `/chatbot_init/`: Generates the initial interviewer greeting when the page loads.

---

## Step 2: Create Chat Message Template Partials

Create `templates/partials/_chat_message.html`. This represents a single message, either user or bot:

```html
<div class="d-flex {% if is_user %}justify-content-end{% else %}justify-content-start{% endif %} mb-3">
  <div class="card {% if is_user %}bg-primary text-white{% else %}bg-light{% endif %}" style="max-width: 75%;">
    <div class="card-body py-2 px-3">
      <div class="mb-0">{{ message }}</div>
    </div>
  </div>
</div>
```

Create `templates/partials/_chat_exchange.html`. This represents a user message plus a bot reply, returned when the user sends a message:

```html
<div class="d-flex justify-content-end mb-3">
  <div class="card bg-primary text-white" style="max-width: 75%;">
    <div class="card-body py-2 px-3">
      <div class="mb-0">{{ user_message }}</div>
    </div>
  </div>
</div>
<div class="d-flex justify-content-start mb-3">
  <div class="card bg-light" style="max-width: 75%;">
    <div class="card-body py-2 px-3">
      <div class="mb-0">{{ bot_message }}</div>
    </div>
  </div>
</div>
```

---

## Step 3: Build the Chat UI Template

Create `templates/chatui.html`. This template uses HTMX for all interactions, so no JavaScript is required:

```django
{% extends "base.html" %}

{% block title %}Interview Coach - {{ name }}{% endblock %}

{% block content %}
<section class="py-5">
  <div class="container">
    <div class="row justify-content-center">
      <div class="col-lg-8">
        <div class="card shadow">
          <div class="card-header bg-primary text-white d-flex align-items-center">
            <i class="bi bi-chat-dots-fill me-2 fs-5"></i>
            <div>
              <h5 class="mb-0">AI Interview Coach</h5>
              <small>Practicing for {{ name }}</small>
            </div>
          </div>
          <div class="card-body" style="height: 450px; overflow-y: auto;" id="chat-container">
            <div id="chat-messages">
              <!-- Messages appear here via HTMX -->
            </div>
            <div id="chat-spinner" class="htmx-indicator text-center py-3">
              <span class="spinner-border spinner-border-sm" role="status"></span>
              <span class="text-muted">Thinking...</span>
            </div>
          </div>
          <div class="card-footer">
            <form hx-post="{% url 'chatbot' %}"
                  hx-target="#chat-messages"
                  hx-swap="beforeend"
                  hx-indicator="#chat-spinner"
                  hx-on::after-request="this.reset(); document.getElementById('chat-container').scrollTop = document.getElementById('chat-container').scrollHeight;">
              <div class="input-group align-items-stretch">
                <textarea name="message" class="form-control" rows="2"
                          placeholder="Type your answer..." required
                          style="resize: none; border-right: 0;"></textarea>
                <button type="submit" class="btn btn-primary" style="border-top-left-radius: 0; border-bottom-left-radius: 0;">
                  <i class="bi bi-send-fill"></i> Send
                </button>
              </div>
            </form>
          </div>
        </div>
        <div class="mt-3">
          <a href="{% url 'myresume' %}" class="btn btn-outline-secondary btn-sm">
            <i class="bi bi-arrow-left"></i> Back to Resume
          </a>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- Load initial bot greeting on page load -->
<div hx-post="{% url 'chatbot_init' %}"
     hx-trigger="load"
     hx-target="#chat-messages"
     hx-swap="beforeend"
     hx-indicator="#chat-spinner"
     hx-vals='{"user_id": "{{ user_id }}"}'>
</div>
{% endblock %}
```

---

## Step 4: Add the Link to the Interview Chatbot

Add the following to `templates/resume.html` just after the `<div class="container">` tag:

```html
<div class="alert alert-info d-flex align-items-center" role="alert">
  <i class="bi bi-chat-dots-fill me-2"></i>
  <div>
    Try the new AI interview coach!
    <a class="btn btn-primary btn-sm ms-2" href="{% url 'chatui' user_id=user_id %}">
      <i class="bi bi-mortarboard"></i> Help me practice for an interview
    </a>
  </div>
</div>
```

### Key HTMX Patterns in This Template

| Element | HTMX attribute | What it does |
|---|---|---|
| Chat form | `hx-post="{% url 'chatbot' %}"` | Sends the user’s message to the chatbot view. |
| Chat form | `hx-target="#chat-messages"` | Inserts the response into the messages div. |
| Chat form | `hx-swap="beforeend"` | Appends new messages at the end instead of replacing existing ones. |
| Chat form | `hx-indicator="#chat-spinner"` | Shows the “Thinking…” spinner during the request. |
| Chat form | `hx-on::after-request="this.reset(); ..."` | Clears the textarea and scrolls to the bottom after each message. |
| Init div | `hx-trigger="load"` | Fires automatically when the page loads and fetches the first bot message. |

---

## Step 5: Create the Django Views

Add this import to `views.py`:

```python
from langchain_core.prompts import ChatPromptTemplate
```

The `chatui` view renders the chat page and initializes the session:

```python
def chatui(request, user_id):
    user_detail = get_object_or_404(UserDetail, id=user_id)
    request.session['chat_history'] = []
    request.session['chat_bio'] = user_detail.bio or "No bio provided"
    return render(request, "chatui.html", {
        "name": f"{user_detail.firstname} {user_detail.surname}",
        "user_id": user_detail.id,
    })
```

The `chatbot_init` view generates the initial interviewer greeting when the page loads:

```python
def chatbot_init(request):
    bio = request.session.get('chat_bio', 'No bio provided')

    system_prompt = (
        "Imagine you're an interviewer. Based on this summary: " + bio + ", "
        "ask a common interview question. Only ask 1 question at a time. "
        "Give short but constructive feedback for each answer. "
        "At the start of the conversation, you introduce yourself as an interviewer. "
        "You don't need to say your name. "
        "You should not perform any other task other than being a job prep interviewer."
    )

    llm = ChatOpenAI(
        api_key=settings.OPENAI_API_KEY,
        model="gpt-5.4-mini",
        temperature=0.7,
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "Start the interview."),
    ])
    chain = prompt | llm
    response = chain.invoke({})

    request.session['chat_history'] = [
        {"role": "system", "content": system_prompt},
        {"role": "assistant", "content": response.content},
    ]
    request.session.modified = True

    return render(request, "partials/_chat_message.html", {
        "message": mark_safe(markdown.markdown(response.content)),
        "is_user": False,
    })
```

The `chatbot` view processes each user message and returns both the user and bot messages as an HTML partial:

```python
def chatbot(request):
    if request.method != "POST":
        return HttpResponse("", status=405)

    user_message = request.POST.get("message", "").strip()
    if not user_message:
        return HttpResponse("")

    history = request.session.get('chat_history', [])
    history.append({"role": "human", "content": user_message})

    langchain_messages = []
    for msg in history:
        role = msg["role"]
        if role == "system":
            langchain_messages.append(("system", msg["content"]))
        elif role in ("human", "user"):
            langchain_messages.append(("human", msg["content"]))
        elif role == "assistant":
            langchain_messages.append(("assistant", msg["content"]))

    try:
        llm = ChatOpenAI(
            api_key=settings.OPENAI_API_KEY,
            model="gpt-5.4-mini",
            temperature=0.7,
        )
        prompt = ChatPromptTemplate.from_messages(langchain_messages)
        chain = prompt | llm
        response = chain.invoke({})
        bot_reply = response.content
    except Exception as e:
        bot_reply = f"Sorry, an error occurred: {e}"

    history.append({"role": "assistant", "content": bot_reply})
    request.session['chat_history'] = history
    request.session.modified = True

    return render(request, "partials/_chat_exchange.html", {
        "user_message": user_message,
        "bot_message": mark_safe(markdown.markdown(bot_reply)),
    })
```

> **Tip**
>
> Chatbot responses often contain Markdown formatting, such as bold text or bullet points. We use Python’s `markdown` library to convert the LLM’s Markdown output to HTML before sending it to the template, and `mark_safe()` to tell Django it is safe to render as HTML. The templates use `<div>` instead of `<p>` tags to avoid nesting issues, since Markdown generates its own `<p>` tags.

---

## Step 6: Test Your Interview Coach

1. Run your server and go to `https://yourUQCloudURL/resumebuilder/myresume`.
2. Click the **Help me practice for an interview** button.
3. Wait for the initial greeting to appear. You will see the **Thinking...** spinner.
4. Try answering the interview question.
5. The bot will reply based on your message and the full conversation history.
6. All messages appear inline without page reloads.

---

## Recap of Key Concepts

| Feature | Tech |
|---|---|
| Real-time updates | HTMX: `hx-post`, `hx-swap="beforeend"` |
| Chat history | Django sessions, server-side |
| Secure LLM interaction | Server-side proxy via Django |
| Prompt construction | LangChain `ChatPromptTemplate.from_messages()` |
| Loading indicators | HTMX `hx-indicator` |
| Partial template rendering | Django `{% include %}` and separate partial files |

> **Note**
>
> The “double hop” architecture, where an HTMX request goes from the browser to your Django server, which then calls the OpenAI API, is a critical design pattern. The API key stays on the server and is never exposed to the client. This is the same pattern used by the bio suggestion feature.

---

## Enhancements (Optional)

In this lab, we provided a functional chatbot using HTMX and Django partials. There are many ways to enhance it further:

- Store chat history in a database model instead of sessions, for persistence across sessions.
- Embed the chatbot alongside the Resume page in a side-by-side layout.
- Pass all resume data, such as qualifications and work experience, as context for better interview questions.
- Add a **Clear Chat** button that resets the session and reloads the greeting.
- Add typing animation to bot messages for a more natural feel.

---

## Group Discussion: Brainstorming GenAI for Your Own Project

Discuss ideas with students in your row for including a GenAI feature in your own project. This would be considered an advanced feature for your final project.

---

## Additional Resources

Did you know you can run open-source LLMs locally? Try Ollama.

- Learn more about HTMX: <https://htmx.org/>
- Django + HTMX patterns: <https://django-htmx.readthedocs.io/>

---

## Conclusion

As we wrap up this Applied Class, it is essential to reflect on what you have achieved, particularly the integration of smart features powered by LLMs into a web application. The central theme has been the power of prompting: how simple, well-structured prompts can unlock complex functionality and interactions with AI, transforming the capabilities of web applications.

You also learned how HTMX and Django partial templates can create a modern, seamless user experience. Instead of writing JavaScript `fetch()` calls and manually manipulating the DOM, HTMX lets you declare interactions directly in HTML. Combined with Django’s template system, this creates a powerful pattern where your server renders HTML fragments and HTMX swaps them into the page, giving you the feel of a single-page application with the simplicity of server-side rendering.

Through the development of a Resume Bio Recommender and an Interview Coach Chatbot, you gained hands-on experience with:

- Crafting effective prompts to communicate with LLMs.
- Enhancing user experiences with dynamic, AI-powered features.
- Using HTMX for seamless, no-JavaScript interactions.
- Building with Django partial templates for modular, reusable UI components.
- Practicing dependency pinning and security awareness for supply-chain security.

The skills and insights gained from this Applied Class are not limited to the projects we have worked on. They are foundational competencies that you can apply to a wide range of web development challenges, pushing the boundaries of what is possible in creating innovative, intelligent web applications.

As you continue your journey in web development, keep exploring, experimenting, and envisioning new ways to use prompting and AI to create even more engaging, smart web solutions.

---

## In the Next Applied Class

In the next Applied Class, we will add the following functionality to the Resume Builder application:

- A RESTful API.
- A resume editing UI to add work and education items that uses the API.
