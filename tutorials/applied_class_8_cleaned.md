# INFS3202/7202 Applied Class 8: Creating and Using RESTful APIs & Google Social Login
In Applied Class 8 you will complete the ResumeBuilder Web Application. We will focus on completing the Edit Resume functionality, a critical component that allows users to personalize their resumes effectively. Social login using Google will also be covered.

In this lab you will learn to:

Develop a RESTful API: We will design and implement a RESTful API using the Django REST Framework. This API will serve as the backend, handling requests to manage resume data including educational qualifications and work experience.

Enable Client-Side CRUD on the Resume Page: By utilizing the API, editing the Resume page will operate entirely on the client-side. You will implement JavaScript to make calls to the API, enabling you to add, edit, and delete Education entries. The key to a seamless user experience is updating the user interface without needing to reload the page. You will implement this by dynamically updating the UI in response to user actions and API responses.

Integrate Social Login via Google: To simplify the login process, you will implement social login functionality using Google. This feature allows users to sign in with their Google accounts, eliminating the need to create and remember a new password. You’ll learn to authenticate and authorise users.

Adding new Education Entries.

> **Figure 1: Adding new Education Entries**
## What is JSON?
JSON (JavaScript Object Notation) is a lightweight data-interchange format that is easy for humans to read and write, and easy for machines to parse and generate. RESTful APIs commonly use JSON to format the data being sent and received. This ensures a standardized data structure across different systems and platforms, enhancing both developer productivity and communication between client and server.

JSON (JavaScript Object Notation) is a popular format for exchanging data between a server and a client and is frequently used in web applications. Understanding how lists and objects are represented in JSON is crucial for efficiently managing and manipulating data in modern web development.

### JSON Objects
A JSON object is an unordered set of name/value pairs. Objects are enclosed in curly braces {}. Each name in the object is followed by a colon : and the name/value pairs are separated by commas. This format is analogous to dictionaries in Python or objects in JavaScript.

For example, here’s how a person might be represented as a JSON object:

{
  "firstName": "Mary",
  "lastName": "Wise",
  "isStudent": false
}

In this example: - firstName, lastName, and isStudent are names (or keys). - "Mary", "Wise" and false are the corresponding values associated with these names.

### JSON Lists
A JSON list is an ordered collection of values, which are enclosed in square brackets []. Lists in JSON are similar to arrays in JavaScript or lists in Python. They can contain values of different types, including strings, numbers, objects, arrays, booleans, or null.

Here’s an example of a JSON list containing several values:

[ "apple", "banana", "cherry" ]

Lists can also contain objects. For instance, a list of people might look like this:

[
  {"firstName": "John", "lastName": "Doe"},
  {"firstName": "Jane", "lastName": "Smith"},
  {"firstName": "Liz", "lastName": "Chen"}
]

This list contains three objects, each representing a person with properties for their first name and last name.

### Combining Lists and Objects
Lists and objects can be nested within each other to represent complex data structures. For example, if you want to include a list of hobbies for each person in the earlier example, you could modify it like this:

[
  {
    "firstName": "John",
    "lastName": "Doe",
    "hobbies": ["reading", "cycling", "hiking"]
  },
  {
    "firstName": "Jane",
    "lastName": "Smith",
    "hobbies": ["painting", "singing"]
  },
  {
    "firstName": "Liz",
    "lastName": "Chen",
    "hobbies": ["gardening", "gaming"]
  }
]

In this structure, each person not only has basic information but also a list of hobbies. This example illustrates how JSON’s flexibility allows for a straightforward representation of even complex and hierarchical data. This capability is particularly valuable in web development, where client-server communications and configuration data often require such structures.

## Understanding RESTful APIs
RESTful, short for Representational State Transfer, is an architectural style for designing networked applications. It relies on a stateless, client-server, cacheable communications protocol — the standard web protocol HTTP. RESTful applications use HTTP requests to perform CRUD (Create, Read, Update, Delete) operations.

### Why RESTful was Developed
REST was developed to provide a simpler, more cohesive approach to designing network applications while reducing the complexity of communication between client and server. It emphasizes scalability, generality of interfaces, and independent deployment of components. This approach allows developers to build reliable, performant, and scalable web services.

### Main HTTP Methods
Typically, a RESTful API might have URLs (endpoints) structured like the following:

/qualification for retrieving all education entries

/qualification/{id} for operations on a specific education entry, identified by its unique ID

GET: Retrieves data from a server at the specified resource. For example, a GET request to /qualification might retrieve a list of all education entries.

POST: Sends data to the server to create a new resource. For instance, POSTing to /qualification with education data will create a new education entry.

PUT: Updates an existing resource with the provided data. For example, a PUT request to /qualification/{id} will update the education entry with the specified ID.

DELETE: Removes the specified resource. A DELETE request to /qualification/{id} would delete the education entry with that ID.

By using RESTful services and JSON, developers can ensure that their applications are flexible, scalable, and suitable for a wide range of distributed environments. RESTful APIs return data by default in JSON format.

## Building a RESTful API with Django REST Framework
In this section, you’ll build a RESTful API that allows clients to interact with user qualifications and work experience records. We’ll use Django REST Framework (DRF) to easily expose your Django models through a clean and testable API interface.

🔍 What You’ll Do

Install and configure Django REST Framework
Create serializers for Qualification and WorkExperience
Create viewsets that define how data is fetched and manipulated
Define URL routes for your API
Test the API using the built-in DRF web interface
> **Note:**
We’ll keep everything in the same Django app, and assume the models are already defined in models.py as shown below.

### Step 1: Install Django REST Framework

First, make sure DRF is installed:

pip install djangorestframework

Then add 'rest_framework' to your INSTALLED_APPS in settings.py:

INSTALLED_APPS = [
    ...
    'rest_framework',
]

### Step 2: Create Serializers

Serializers convert Django models into JSON (and back again). Create a new file called serializers.py in your app folder:

from rest_framework import serializers
from .models import Qualification, WorkExperience

class QualificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Qualification
        fields = '__all__'

class WorkExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkExperience
        fields = '__all__'

> **Tip:**
Serializers act like Django forms for your API: they validate, format, and transform data between Python objects and JSON. They are tightly connected to your models.

> **Note:**
'__all__' is a shorthand in Django REST Framework’s ModelSerializer that means include all fields defined in the associated model.

### Step 3: Create ViewSets

ViewSets in DRF handle the logic for different HTTP methods (GET, POST, PUT, DELETE) automatically. Add the following imports and class-based viewsets to your views.py file:

from rest_framework import viewsets
from .models import Qualification, WorkExperience
from .serializers import QualificationSerializer, WorkExperienceSerializer

class QualificationViewSet(viewsets.ModelViewSet):
    queryset = Qualification.objects.all()
    serializer_class = QualificationSerializer

    def get_queryset(self):
        user_id = self.request.query_params.get('user_id')
        if user_id:
            return self.queryset.filter(user_id=user_id)
        return self.queryset

class WorkExperienceViewSet(viewsets.ModelViewSet):
    queryset = WorkExperience.objects.all()
    serializer_class = WorkExperienceSerializer

    def get_queryset(self):
        user_id = self.request.query_params.get('user_id')
        if user_id:
            return self.queryset.filter(user_id=user_id)
        return self.queryset

> **Tip:**
The get_queryset method allows filtering by user_id, just like in the original CodeIgniter example. This is great for retrieving only the data relevant to a specific user.

### Step 4: Set Up URLs

In your app directory, update urls.py by registering the new viewsets:

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import QualificationViewSet, WorkExperienceViewSet

router = DefaultRouter()
router.register(r'qualifications', QualificationViewSet)
router.register(r'work-experiences', WorkExperienceViewSet)

urlpatterns = [
    ...
    path('api/', include(router.urls)),
    ...
]

This code block uses Django REST Framework’s DefaultRouter to automatically generate URL patterns for your API views — specifically for ViewSets.

You can also manually map the paths as was shown in the Lecture:

urlpatterns = [
    path('api/qualifications/', QualificationListCreateView.as_view()),
    path('api/qualifications/<int:pk>/', QualificationDetailView.as_view()),
    # ... more for WorkExperience
]

But registering the viewsets automatically creates a full set of RESTful routes:

HTTP Method	URL	Action
GET	/resumebuilder/api/qualifications/	List all items
POST	/resumebuilder/api/qualifications/	Create new item
GET	/resumebuilder/api/qualifications/<id>/	Retrieve one item
PUT	/resumebuilder/api/qualifications/<id>/	Update item
PATCH	/resumebuilder/api/qualifications/<id>/	Partial update
DELETE	/resumebuilder/api/qualifications/<id>/	Delete item
DefaultRouter:

Saves time and reduces boilerplate
Ensures RESTful conventions are followed
Auto-generates a browsable API UI at those endpoints
### Step 5: Collect Static Files (for DRF’s UI)

When using Django in production, static files (like the JavaScript, CSS, and images used by the Django REST Framework API browser) are not served automatically. We need to collect them into one place and make sure they are served by Nginx, which is much better suited for serving static content.

Django’s collectstatic command gathers all static files from your apps and places them into a single directory. This directory can then be exposed to the browser via Nginx.

These steps were explained in previous labs, but here’s a quick recap:

Create the output folder for collected static files create the folder if it does not exist yet:

mkdir -p /var/www/htdocs/resumebuilder_static/

📁 This is safe to do because /var/www/htdocs/ is already set as the web root for Nginx.

Add the following lines to your settings.py if they are not already present:

# The base URL where static files will be served
STATIC_URL = '/resumebuilder_static/'

# The directory where collectstatic will place all static files
STATIC_ROOT = "/var/www/htdocs/resumebuilder_static/"  # Used in production

Run the collectstatic command to copy all required static files to that folder:

python manage.py collectstatic

✅ You should now see folders like rest_framework/ and admin/ inside /var/www/htdocs/resumebuilder_static/.

Once this is done, Nginx can serve these files directly to the browser, and the APIs browsable interface will work as expected.

### Step 6: Test Your API via Browser

Navigate to:

https://yourUQCloudURL/resumebuilder/api/qualifications/ — view or create qualifications
https://yourUQCloudURL/resumebuilder/api/work-experiences/ — view or create work experiences
Use the interface to try out Creating, Updating and Deleting Entries.

The DRF UI

> **Figure 2: The DRF UI**
> **Tip:**
The DRF web interface is an amazing feature—it lets you interact with your API through the browser before you even write any frontend code.

> **Tip:**
Once your API is set up, visit yourUQCloudZoneURL/resumebuilder/education to see the JSON that is returned. This can be done using tools like cURL or Postman, which are great for testing API endpoints. In this lab, you will write JavaScript to interact with this API, completing the client-side functionality for the ResumeBuilder project. This approach not only reinforces backend API skills but also enhances your frontend development capabilities.

### Recap: Setting up a RESTful API

Concept	Django File	What It Does
Model	models.py	Defines the database structure
Serializer	serializers.py	Converts model instances to/from JSON
ViewSet	views.py	Handles API logic for GET, POST, etc.
URL Router	urls.py	Maps endpoints like /api/qualifications/
DRF Interface	browser	Test everything interactively
## Using the Web Browser Fetch API
The Fetch API provides a JavaScript interface for accessing and manipulating parts of the HTTP pipeline, such as requests and responses. It provides a more powerful and flexible feature set compared to older methods like XMLHttpRequest. One of the key features of the Fetch API is that it uses Promises, which enables a simpler and cleaner way to handle asynchronous operations compared to callbacks.

The Fetch API works by making HTTP requests to web servers. You can use it to submit data to a server or retrieve data from it, which makes it perfect for creating RESTful services. Fetch can handle all types of HTTP requests (GET, POST, PUT, DELETE, etc.) and works with other technologies such as CORS and HTTP headers.

Here’s a basic breakdown of how to use the Fetch API:

Making Requests: You use the fetch() function, which accepts the URL of the resource you want to fetch and an optional configuration object where you can specify the method, headers, body, and other settings.

Handling Responses: The fetch() function returns a Promise that resolves with the Response object once the request completes. The Response object does not directly contain the actual body but provides methods to handle it, such as json(), text(), or blob().

Error Handling: If the request fails due to network issues, fetch() rejects the Promise. It’s important to note that HTTP error statuses (like 404 or 500) do not cause the Promise to be rejected. You must check the ok status or the status code to handle such errors.

Let’s consider an example similar to what might be used in a CRUD interface for managing education details, focusing on a POST request to add a new entry:

const educationData = {
  institution: 'MIT',
  studyType: 'BSc',
  area: 'Computer Science',
  startDate: '2019-08',
  endDate: '2023-05'
};

const apiUrl = 'https://example.com/api/education';

fetch(apiUrl, {
  method: 'POST',  // or 'PUT' if updating
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(educationData)
})
.then(response => {
  if (!response.ok) {
    throw new Error('Network response was not ok');
  }
  return response.json();  // Parse JSON response into native JavaScript objects
})
.then(data => {
  console.log('Success:', data);
  alert('Education added successfully!');
})
.catch(error => {
  console.error('Error:', error);
  alert('Error adding education.');
});

Key Points in the Example:

Setting Method and Headers: The method is set to ‘POST’ to create a new resource, and the Content-Type header is set to ‘application/json’ to indicate that the payload is JSON.

Body Content: The body of the request is the stringified version of the educationData object.

Handling Response: The response from the server is first checked to ensure it was successful using response.ok. It then processes the JSON body of the response to use in the application.

Error Handling: Any network errors or failure to receive a successful response from the server results in catching and logging the error.

This example provides a foundation for understanding how to perform HTTP operations using the Fetch API, crucial for interacting with APIs in modern web applications.

## Understanding the HTML <template> Tag
The HTML <template> tag is a mechanism for holding client-side content that you don’t want to be rendered when the page loads. Instead, you can use it as a template in your JavaScript that you’ll instantiate and add to the document later. This is particularly useful when you need to dynamically generate parts of your webpage which are not visible immediately but might be needed later, such as during user interactions.

Features of the <template> Tag:

Non-rendering: Content inside a <template> tag is not displayed on the page when it loads. The content can contain any HTML, including images, tables, and other resources that are parsed but not rendered.

Reusable: The content can be cloned and inserted in the document multiple times using JavaScript. This avoids redundancy in HTML code and allows for dynamic generation of content based on user actions or data received from the server.

Efficiency: Since the content is only parsed and not rendered, it can improve the page’s load time and performance by not processing content until necessary.

Using the <template> tag typically involves the following steps:

Define the Template: Wrap the repeatable HTML content that you intend to use multiple times throughout your application inside a <template> tag.

Access and Clone the Template in JavaScript: When needed, you can access this template, clone its content, and manipulate it before injecting it into the document.

Insert the Cloned Content: Finally, you append the cloned content to the document so it becomes part of the DOM and is rendered on the page.

Suppose you’re building a feature on a website that allows users to dynamically add input forms to collect data. You can use the <template> tag to hold the markup for the input form and then use JavaScript to add a new form each time the user requests it.

HTML:

<template id="userFormTemplate">
  <div class="user-form">
    <label for="name">Name:</label>
    <input type="text" id="name" name="name">
    <button type="button">Submit</button>
  </div>
</template>

JavaScript:

document.getElementById('addFormBtn').addEventListener('click', function() {
  const template = document.getElementById('userFormTemplate');
  const clone = template.content.cloneNode(true); // Deep clone the template content
  document.body.appendChild(clone); // Append the cloned content to the body
});

Explanation:

The <template> tag contains an HTML structure for a user input form.
A button with an event listener (addFormBtn) triggers the addition of a new form.
When the button is clicked, the content of the <template> is accessed, cloned, and appended to the body of the document.
The <template> tag is a powerful tool in HTML for managing and reusing chunks of markup. It keeps the initial page load light and helps dynamically insert content as needed, making it ideal for modern, interactive web applications that require dynamic content manipulation.

## Implement the Add, Edit and Delete Education Functionality on the Resume Page
Here is what we will implement:

Education HTML Table:
Each row displays details of an education entry along with Edit and Delete buttons.
An ‘Add Education’ button is present above the table to allow users to input new education records.
Education Modal:
A Bootstrap modal is used for both adding new entries and editing existing ones.
Contains form fields for entering institution, degree, field of study, start date, and end date.
The modal adapts for either adding a new entry or updating an existing one based on user interaction.
Alerts:
A dynamically controlled alert section below the table to provide feedback after actions are taken (add, edit, delete). Alerts disappear after five seconds.
### Process Overview

the initial tables are rendered server-side by Django (no initial REST “list” call)
every API request carries { csrf_token } for security
the user’s primary-key is injected as const USER_ID = {{ user_id }}; and sent on every POST/PUT
rows produced by the Django loops are annotated with data-id and data-type so the JS can edit / delete them in place
### Step 1: Setup the Resume HTML Template

Change the resume.html file to display tables for the Qualifications and Work Experience. Then add in the HTML Templates and Add/Edit Form Modals. These have been designed to handle both Qualification and Work Experience.

{% extends "base.html" %}

{% block title %}{{ name }}'s Resume{% endblock %}

{% block content %}
<section class="py-5">
  <div class="container">
    <div class="alert alert-info d-flex align-items-center" role="alert">
      <i class="bi bi-chat-dots-fill me-2"></i>
      <div>
        Try the new AI interview coach!
        <a class="btn btn-primary btn-sm ms-2" href="{% url 'chatui' user_id=user_id %}">
          <i class="bi bi-mortarboard"></i> Help me practice for an interview
        </a>
      </div>
    </div>
    <h2 class="mb-4">{{ name }}'s Resume</h2>

    <div class="mb-4">
      {% include "partials/_bio_section.html" %}
    </div>

    <p><strong><i class="bi bi-phone"></i> Mobile:</strong> {{ mobileno }}</p>

    <!-- # ------------ Alert (timed) ------------ # -->
  <div id="crudAlert" class="alert alert-dismissible fade show mt-2 d-none" role="alert">
    <span id="crudAlertMsg"></span>
    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
  </div>

  <!-- # ------------ Education ------------ # -->
  <h3>Education</h3>
  <table class="table">
    <thead>
      <tr>
        <th>Institution</th>
        <th>Degree / Title</th>
        <th>Completed</th>
        <th>Actions</th>
      </tr>
    </thead>
    <tbody id="qualTableBody">
      {% for q in qualifications %}
        <tr data-type="qual" data-id="{{ q.id }}">
          <td class="q-uni fw-semibold">{{ q.university }}</td>
          <td class="q-title">{{ q.title }}</td>
          <td class="q-date">{{ q.date_completed }}</td>
          <td>
            <button class="btn btn-sm btn-primary me-1 edit-row">Edit</button>
            <button class="btn btn-sm btn-danger  del-row">Delete</button>
          </td>
        </tr>
      {% empty %}
        <tr><td colspan="4"><em>No qualifications yet</em></td></tr>
      {% endfor %}
    </tbody>
  </table>
  <button class="btn btn-primary w-100 mb-4" id="addQualBtn">Add Education</button>

  <!-- # ------------ Work Experience ------------ # -->
  <h3>Work Experience</h3>
  <table class="table">
    <thead>
      <tr>
        <th>Job Title</th>
        <th>Company</th>
        <th>Period</th>
        <th>Actions</th>
      </tr>
    </thead>
    <tbody id="workTableBody">
      {% for w in work_experience %}
        <tr data-type="work" data-id="{{ w.id }}">
          <td class="w-title fw-semibold">{{ w.job_title }}</td>
          <td class="w-company">{{ w.company }}</td>
          <td class="w-period">
            {{ w.start_date }}{% if w.end_date %} – {{ w.end_date }}{% else %} – Present{% endif %}
          </td>
          <td>
            <button class="btn btn-sm btn-primary me-1 edit-row">Edit</button>
            <button class="btn btn-sm btn-danger  del-row">Delete</button>
          </td>
        </tr>
      {% empty %}
        <tr><td colspan="4"><em>No work experience yet</em></td></tr>
      {% endfor %}
    </tbody>
  </table>
  <button class="btn btn-primary w-100 mb-4" id="addWorkBtn">Add Work Experience</button>



  <!-- # ------------ Shared Bootstrap modal ------------ # -->
  <div class="modal fade" id="crudModal" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog">
      <div class="modal-content">
        <form id="crudForm">
          <div class="modal-header">
            <h5 class="modal-title" id="crudModalLabel">Add</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>

          <div class="modal-body">
            {# -------- Education fields -------- #}
            <div class="edu-fields">
              <div class="mb-3">
                <label for="qualUni" class="form-label fw-semibold">University</label>
                <input type="text" class="form-control"
                       id="qualUni" name="qual_university" required>
              </div>
          
              <div class="mb-3">
                <label for="qualTitle" class="form-label fw-semibold">Degree / Title</label>
                <input type="text" class="form-control"
                       id="qualTitle" name="qual_title" required>
              </div>
          
              <div class="mb-3">
                <label for="qualDate" class="form-label fw-semibold">Date completed</label>
                <input type="date" class="form-control"
                       id="qualDate" name="qual_date" required>
              </div>
            </div>
          
            {# -------- Work-experience fields -------- #}
            <div class="work-fields d-none">   {#  d-none so only one group is visible at first #}
              <div class="mb-3">
                <label for="workTitle" class="form-label fw-semibold">Job title</label>
                <input type="text" class="form-control"
                       id="workTitle" name="work_title" required>
              </div>
          
              <div class="mb-3">
                <label for="workCompany" class="form-label fw-semibold">Company</label>
                <input type="text" class="form-control"
                       id="workCompany" name="work_company" required>
              </div>
          
              <div class="row g-3">
                <div class="col-md-6">
                  <label for="workStart" class="form-label fw-semibold">Start date</label>
                  <input type="date" class="form-control"
                         id="workStart" name="work_start" required>
                </div>
                <div class="col-md-6">
                  <label for="workEnd" class="form-label fw-semibold">End date (optional)</label>
                  <input type="date" class="form-control"
                         id="workEnd" name="work_end">
                </div>
              </div>
          
              <div class="mb-3">
                <label for="workDescr" class="form-label fw-semibold">Description</label>
                <textarea class="form-control" id="workDescr"
                          name="work_descr" rows="2"></textarea>
              </div>
            </div>
          </div>          

          <input type="hidden" id="rowId">
          <input type="hidden" id="crudType">

          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
            <button type="submit" class="btn btn-primary" id="saveBtn">Save</button>
          </div>
        </form>
      </div>
    </div>
  </div>

  <!-- # ------------ <template> rows for JS “Add” ------------ # -->
  <template id="qualRowTmpl">
    <tr data-type="qual">
      <td class="q-uni fw-semibold"></td>
      <td class="q-title"></td>
      <td class="q-date"></td>
      <td>
        <button class="btn btn-sm btn-primary me-1 edit-row">Edit</button>
        <button class="btn btn-sm btn-danger  del-row">Delete</button>
      </td>
    </tr>
  </template>
  <template id="workRowTmpl">
    <tr data-type="work">
      <td class="w-title fw-semibold"></td>
      <td class="w-company"></td>
      <td class="w-period"></td>
      <td>
        <button class="btn btn-sm btn-primary me-1 edit-row">Edit</button>
        <button class="btn btn-sm btn-danger  del-row">Delete</button>
      </td>
    </tr>
  </template>

  </div>
</section>

{% endblock %}

### Step 2: Add the Fetch API JavaScript Code

Place the following code before the closing {% endblock %} in the resume.html file:

<script type="module">
  /* ——— constants ——— */
  const API = {
    qual : '/resumebuilder/api/qualifications/',
    work : '/resumebuilder/api/work-experiences/'
  };
  const USER_ID  = "{{ user_id }}";                        // injected by Django
  const CSRF     = "{{csrf_token}}";

  /* grab the container divs once */
  const eduFields  = document.querySelector('.edu-fields');
  const workFields = document.querySelector('.work-fields');

  function setDisabled(group, state){
    // state = true  -> disable + not required
    // state = false -> enable  + required (unless optional)
    group.querySelectorAll('input, textarea')
        .forEach(el => {
          el.disabled  = state;
          if (el.hasAttribute('required')) el.required = !state;
        });
  }

  /* show the requested group and disable the other */
  function switchFields(type){
    const showEdu = (type === 'qual');

    eduFields .classList.toggle('d-none', !showEdu);
    workFields.classList.toggle('d-none',  showEdu);

    setDisabled(eduFields , !showEdu);
    setDisabled(workFields,  showEdu);
  }

  
  /* ——— helper functions ——— */
  function alertMsg(txt, ok=true) {
    crudAlertMsg.textContent = txt;
    crudAlert.classList.remove('d-none', 'alert-success', 'alert-danger');
    crudAlert.classList.add(ok ? 'alert-success' : 'alert-danger');
    setTimeout(()=>crudAlert.classList.add('d-none'), 5000);
  }
  function opts(method, body=null){
    return {
      method,
      headers:{'Content-Type':'application/json','X-CSRFToken':CSRF},
      body: body ? JSON.stringify(body) : null
    };
  }
  function period(s,e){return e?`${s} – ${e}`:`${s} – Present`;}
  
  /* ——— modal logic ——— */
  const modal = bootstrap.Modal.getOrCreateInstance(crudModal);
  
  function openModal(type, data=null){
    crudType.value = type;
    rowId.value    = data?.id ?? '';
    crudModalLabel.textContent = (data?'Edit':'Add') + (type==='qual'?' Education':' Work Experience');
  
    switchFields(type);   // hides + disables the inactive group

    crudForm.reset();
    if(data){
      if(type==='qual'){
        qualUni.value   = data.university;
        qualTitle.value = data.title;
        qualDate.value  = data.date_completed;
      }else{
        workTitle.value   = data.job_title;
        workCompany.value = data.company;
        workStart.value   = data.start_date;
        workEnd.value     = data.end_date ?? '';
        workDescr.value   = data.description ?? '';
      }
    }
    modal.show();
  }
  
  /* ——— open modal buttons ——— */
  addQualBtn.onclick = ()=>openModal('qual');
  addWorkBtn.onclick = ()=>openModal('work');
  
  /* ——— submit (add / edit) ——— */
  crudForm.onsubmit = async e=>{
    e.preventDefault();
    const type = crudType.value;
    const pk   = rowId.value;
    const url  = pk ? API[type]+pk+'/' : API[type];
    const method = pk ? 'PUT' : 'POST';
  
    const body = type==='qual'
      ? { title:qualTitle.value, university:qualUni.value,
          date_completed:qualDate.value, user:USER_ID }
      : { job_title:workTitle.value, company:workCompany.value,
          start_date:workStart.value, end_date:workEnd.value||null,
          description:workDescr.value, user:USER_ID };
  
    try{
      const res  = await fetch(url, opts(method, body));
      if(!res.ok) throw Error();
      const data = await res.json();
  
      if(type==='qual'){
        if(pk){
          const tr=document.querySelector(`tr[data-type="qual"][data-id="${pk}"]`);
          tr.querySelector('.q-uni').textContent   = data.university;
          tr.querySelector('.q-title').textContent = data.title;
          tr.querySelector('.q-date').textContent  = data.date_completed;
        }else{
          const row=qualRowTmpl.content.cloneNode(true);
          row.firstElementChild.dataset.id=data.id;
          row.querySelector('.q-uni').textContent   = data.university;
          row.querySelector('.q-title').textContent = data.title;
          row.querySelector('.q-date').textContent  = data.date_completed;
          qualTableBody.appendChild(row);
        }
      }else{
        if(pk){
          const tr=document.querySelector(`tr[data-type="work"][data-id="${pk}"]`);
          tr.querySelector('.w-title').textContent   = data.job_title;
          tr.querySelector('.w-company').textContent = data.company;
          tr.querySelector('.w-period').textContent  = period(data.start_date,data.end_date);
        }else{
          const row=workRowTmpl.content.cloneNode(true);
          row.firstElementChild.dataset.id=data.id;
          row.querySelector('.w-title').textContent   = data.job_title;
          row.querySelector('.w-company').textContent = data.company;
          row.querySelector('.w-period').textContent  = period(data.start_date,data.end_date);
          workTableBody.appendChild(row);
        }
      }
      modal.hide();
      alertMsg('Saved ✔');
    }catch{alertMsg('Save failed',false);}
  };
  
  /* ——— delegated edit / delete ——— */
  document.addEventListener('click', async e=>{
    if(e.target.classList.contains('edit-row')){
      const tr   = e.target.closest('tr');
      const type = tr.dataset.type;
      const id   = tr.dataset.id;
      const res  = await fetch(API[type]+id+'/');
      const data = await res.json();
      openModal(type,data);
    }
  
    if(e.target.classList.contains('del-row')){
      if(!confirm('Really delete?')) return;
      const tr=e.target.closest('tr');
      const type=tr.dataset.type;
      const id=tr.dataset.id;
      try{
        const res=await fetch(API[type]+id+'/', opts('DELETE'));
        if(!res.ok) throw Error();
        tr.remove();
        alertMsg('Deleted ✔');
      }catch{alertMsg('Delete failed',false);}
    }
  });
  </script>

How the code works:

Phase	What happens
Initial load	Rows are rendered by Django ({% for %} loops).
Add / Edit	One modal toggles between Education & Work fields.
Data is sent via POST / PUT to the DRF endpoints with user: USER_ID and X-CSRFToken.
Delete	Event delegation captures the click, confirms, then DELETEs and removes the row.
Feedback	alertMsg() shows a green or red Bootstrap alert for 5 seconds.
You now have a Django-centric page that renders instantly yet still gives users a modern, no-reload CRUD experience powered by your RESTful API.

### Step 3: Test Adding, Editing and Deleting Education Entries

Test out the new functionality to Add, Edit and Delete Education Entries. Make sure your Django Web Server is running.

> **Tip:**
To view the JSON that is sent and received, view the Developer Console in the Web Browser, and click on a request in the Networking tab. You will be able to see the JSON that is sent to the server and the data returned.

Congratulations! You’ve built a RESTful API and used the Fetch API in JavaScript to build an intuitive UI where you are able to perform CRUD operations without reloading the full page.

### Step 4: Update Bio and Mobile No (Challenge)

As a challenge activity, add functionality to update the bio and mobile no.

## Integrate Google Social Login
Integrating social login is crucial for enhancing user convenience and security. By allowing users to log in with their Google accounts, we minimize the barriers to entry, such as the hassle of creating and managing another password. This not only speeds up the registration and login processes but also enhances security by leveraging Google’s robust authentication mechanisms. Additionally, social logins can increase user trust and engagement, as they are using their existing trusted accounts to access our service.

Sign up for a Google Auth ClientID and Secret
Adding social login functionality, such as Google Sign-In, to a web application can greatly enhance user experience by providing a quick and secure way to authenticate.

Here are the steps to sign-up and get a Google Auth Client ID and Secret:

Go to the Google API Console and set up a project in the Google API Console. You can call it INFSResumeBuilder2026.
Google Social Sign up step 1

Go to “Credentials”, then click “Create Credentials”, and select “OAuth client ID”.
Google Social Sign up step 2

Enter your App name and your email address. Then click on the Continue button.
Google Social Sign up step 3

Select User Type as External. Then click on the Continue button.
Google Social Sign up step 4

Read the Data Policy and click on the Continue button.
Google Social Sign up step 5

In the OAuth Overview screen, click Create OAuth Client.
Google Social Sign up step 6

Enter an App name, select Web Application and enter https://infs3202-YOURZONEID.uqcloud.net/resumebuilder/accounts/google/login/callback/ as the Authorized redirect URI. Remember to update the URL with your UQ Cloud Zone ID.
Google Social Sign up step 7

Download your OAuth Client-ID and Secret json file. You will need to enter it later in your settings.py file.
Google Social Sign up step 8

Click on Branding. Update the Authorized Domain, App URL and Google Email Accounts that will be used for Testing.
Google Social Sign up step 9

### Install and Configure django-allauth
We will use Django Allauth in this Lab which is a powerful authentication app for Django that supports both traditional username/password login as well as social authentication. It streamlines the process of user registration, login, email verification, and account management. One of its key features is built-in support for social login providers like Google, Facebook, and GitHub, allowing users to sign in using their existing accounts. The library also handles provider-specific flows and simplifies integration with OAuth2.

### Step 1: Install django-allauth

In your project’s virtual environment, install django-allauth:

pip install "django-allauth[socialaccount]"

### Step 2: Configure django-allauth

Make the following changes in your settings.py file. You won’t be able to paste in the whole thing, but will need to read and replace/add where necessary in your file.


INSTALLED_APPS = [
    ...
    # The following apps are required:
    'allauth',
    'allauth.account',

    # Required for Social Auth Support`.
    'allauth.socialaccount',
    # Required Provider:
    'allauth.socialaccount.providers.google',
]

# Add the allauth Middleware
MIDDLEWARE = (
    ...
    # Add the account middleware as the last item after all of Django's auth
    "allauth.account.middleware.AccountMiddleware",
)


# `allauth` needs a request processor as follows:
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                # Already defined Django-related contexts here

                # `allauth` needs this from django
                'django.template.context_processors.request',
            ],
        },
    },
]
# 'django.template.context_processors.request' was added in a previous Lab
# Including here if that Lab was not followed


# Add the following AUTHENTICATION_BACKENDS
AUTHENTICATION_BACKENDS = [
    
    # Needed to login by username in Django admin, regardless of `allauth`
    'django.contrib.auth.backends.ModelBackend',

    # `allauth` specific authentication methods, such as login by email
    'allauth.account.auth_backends.AuthenticationBackend',
    
]

# Add the Google Account Client ID and Secret from your JSON download

SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'APP': {
            'client_id': 'YOURCLIENT-ID',
            'secret': 'YOURSECRET',
          
        },
        'SCOPE': ['profile','email',],
        'AUTH_PARAMS': {'access_type': 'online'},
        'METHOD': 'oauth2',
        'VERIFIED_EMAIL': True,
    }
   
}

LOGIN_REDIRECT_URL = 'index'
LOGIN_URL = 'login'
LOGOUT_REDIRECT_URL = 'index'
SOCIALACCOUNT_AUTO_SIGNUP = True
ACCOUNT_DEFAULT_HTTP_PROTOCOL='https'

### Step 3: Add the Auth URLs to your project urls.py

urlpatterns = [
    ...
    path('resumebuilder/accounts/', include('allauth.urls')),
    ...
]

### Step 4: Run the Migration for django-allauth

Run the Migrate command to create the tables that django-allauth requires:

python manage.py migrate

### Step 5: Test the Login

Go to https://YourUQCloudZone/resumebuilder/accounts and try the Social Login.
You’ll notice that the login page has no styles - this is as intended by the Django All Auth project.
After login you will be redirected to the Landing Page.
Log in to the Admin Panel, check that your new Google email account details are added to User.
### Step 6: How to Customize the django-allauth Forms

Not required for the Applied Class, but you should do for your project. Here are instructions on how to customize and add styles to the forms. Django All Auth has an example project that uses Bootstrap to customize the login forms: https://docs.allauth.org/en/dev/installation/examples.html

Rough approach:

Clone or browse the allauth repo → examples/regular-django/example/templates/ has a ready-made Bootstrap 5 set.

Copy its templates/allauth/elements/ and templates/allauth/layouts/base.html into your project’s templates directory.

Make sure your base.html pulls in Bootstrap CSS/JS (CDN is fine).

## Adding Authorization
Authorization is the process of determining whether a user has the permission to perform a specific action or access specific resources. In the context of a web application, this typically means controlling access to certain routes and resources based on the user’s identity and their associated privileges.

While UI elements such as navigation links can be shown or hidden based on session data, this alone does not prevent users from directly accessing routes they are not authorized to view. A user might hide a link but still access the route by entering the URL directly into the browser’s address bar. Therefore, it’s crucial to enforce authorization checks on the server side to securely limit access to routes.

### Step 1: Adapt the Nav Bar to the User

Let’s now add authorization logic to your navbar based on:

Whether the user is logged in
Whether the user is an admin (staff)
What are we doing with the navigation?

User status	What they see
Not logged in	Only Home and Login links
Logged in (normal user)	Home, My Resume, Hello username, Logout
Logged in (admin/staff)	Home, My Resume, Manage Subscribers, Hello username, Logout
Update the Nav Bar code in the base.html template:

<div class="collapse navbar-collapse" id="navbarNav">
  <ul class="navbar-nav ms-auto">
    <li class="nav-item">
      <a class="nav-link {% if request.resolver_match.url_name == 'index' %}active{% endif %}" href="{% url 'index' %}">Home</a>
    </li>

    {% if user.is_authenticated %}
      <li class="nav-item">
        <a class="nav-link {% if request.resolver_match.url_name == 'myresume' %}active{% endif %}" href="{% url 'myresume' %}">My Resume</a>
      </li>

      {% if user.is_staff %}
        <li class="nav-item">
          <a class="nav-link {% if request.resolver_match.url_name == 'manage' %}active{% endif %}" href="{% url 'manage' %}">Manage Subscribers</a>
        </li>
      {% endif %}

      <li class="nav-item">
        <a class="nav-link" href="{% url 'account_logout' %}">Logout</a>
      </li>

      <li class="nav-item d-flex align-items-center">
        <span class="navbar-text me-2">
            | Hello, {{ user.username }}!
        </span>
      </li>

    {% else %}
      <li class="nav-item">
        <a class="nav-link" href="{% url 'account_login' %}">Login</a>
      </li>
    {% endif %}
  </ul>
</div>

### Step 2: Update and Restrict Access to Views

Let’s now properly lock down the views to match what you want:

/myresume/ should only be accessible to logged-in users
/manage/ should only be accessible to admin/staff users
View	Who Can Access
Home, About, Landing page	Anyone
My Resume (/myresume/), the chatbot views	Logged-in users only
Manage Subscribers (/manage/)	Staff/Admin users only
Create/Update/Delete Subscriber	Staff/Admin users only
At the top of views.py, near your other imports, add:

from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils.decorators import method_decorator

For myresume, apply the @login_required decorator:

def myresume(request):
    # Try to get or create a UserDetail for the current user
    user_details, created = UserDetail.objects.get_or_create(
        user=request.user,
        defaults={
            "firstname": request.user.first_name or "NoFirstName",
            "surname": request.user.last_name or "NoSurname",
            "mobileno": "0400000000",  # Default mobile number
            "bio": "This user hasn't written a bio yet."  # Default bio
        }
    )

    qualifications = Qualification.objects.filter(user=user_details)
    work_experience = WorkExperience.objects.filter(user=user_details)

    context = {
        "name": f"{user_details.firstname} {user_details.surname}",
        "mobileno": user_details.mobileno,
        "qualifications": qualifications,
        "work_experience": work_experience,
        "bio": user_details.bio,
        "user_id": user_details.id
    }

    return render(request, "resume.html", context)

We have removed the hardcoded user with id=1 with the logged in user. We also populate some of the key UserDetails fields.

Add @login_required to the chatbot views as well.

For ManageSubscribersView, SubscriberCreateView, SubscriberUpdateView, and SubscriberDeleteView,
you should require staff access.

You can decorate the classes like this:

@method_decorator(user_passes_test(lambda u: u.is_staff), name='dispatch')
class ManageSubscribersView(ListView):
    ...

Similarly for the others:

@method_decorator(user_passes_test(lambda u: u.is_staff), name='dispatch')
class SubscriberCreateView(CreateView):
    ...

@method_decorator(user_passes_test(lambda u: u.is_staff), name='dispatch')
class SubscriberUpdateView(UpdateView):
    ...

@method_decorator(user_passes_test(lambda u: u.is_staff), name='dispatch')
class SubscriberDeleteView(DeleteView):
    ...

This ensures only admin users can access manage subscribers.

## ResumeBuilder Enhancements (Optional)
There are a number of enhancements that you can make. These include:

Adding authorization to the API. The API does not have any security.

Support https://jsonresume.org/ Schema, allowing the user to export or use themes for their resume.

Allow users to Publish and select a theme for their resume.

Finally you need a display page for shared Resumes. Have a skills search would be a great addition as well.

We’ll leave it up to you to customize and enhance the app. If you do, it will be a great addition to your Portfolio, especially with the GenAI features.

## Summary
Congratulations on completing the development of your ResumeBuilder application! This project not only adds a significant piece to your professional portfolio but also provides you with a comprehensive understanding of essential web development concepts and practices.

Throughout this journey, you have mastered a wide range of skills and technologies:

Base Templates: You’ve learned how to create and manage base templates, which are crucial for maintaining a consistent layout and design across your application.
Paths: You’ve gained experience in defining and managing routes, a fundamental aspect of any web application that controls how HTTP requests are handled.
Views: You’ve written controllers that act as an intermediary between models and views, handling the data flow and business logic.
Templates: You’ve written controllers that act as an intermediary between models and views, handling the data flow and business logic.
Models: Use classes to describe the tables in your database.
Migrations: You’ve learned about migrations, a method to manage your database schema changes over time in a reliable and easily reversible way.
CRUD Operations: You’ve implemented CRUD operations which are the backbone of most web applications, allowing users to create, read, update, and delete data.
Bootstrap CSS: You’ve used Bootstrap CSS to style your application, gaining insights into responsive design and user interface components that enhance usability and aesthetics.
RESTful APIs: You’ve built RESTful APIs, which are pivotal in modern web development for handling Fetch API calls and connecting with other services or applications.
All of these elements are not only vital for the ResumeBuilder project but are also transferable skills that you can apply to other web frameworks and future projects. The knowledge you’ve acquired here lays a solid foundation for tackling your assessment project and any other complex web applications you might develop in the future.

As you move forward, remember that the skills you’ve honed during this project will serve as invaluable assets in your development career. Continue to explore, experiment, and enhance your capabilities, and you will find yourself well-equipped to take on new challenges and opportunities in the ever-evolving field of web development.

Once again, congratulations on your accomplishment, and best of luck with your assessment project!

## In the Next Applied Class
In Week 10 you will be given time to work on your project and ask your Demonstrator any questions. In your Week 11 Applied Class you will deploy an application to AWS in the cloud.
