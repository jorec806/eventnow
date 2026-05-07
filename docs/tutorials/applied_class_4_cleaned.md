# INFS3202/7202 Applied Class 4: Designing UIs with CSS Frameworks

## Overview

Welcome to Applied Class 4. You have been learning about server-side web development and working with the Django framework. This week focuses on HTML and the Bootstrap 5 CSS framework.

The goal is to improve the visual appeal and usability of the Resume Builder SaaS application. A professional interface that works well across desktop, tablet, and mobile devices is important for any modern SaaS product. Bootstrap 5 provides responsive design features, reusable components, and accessibility-oriented patterns that help developers create attractive and user-friendly websites.

In this Applied Class, you will build the following screens/pages:

1. **Landing Page** — the first page users see. It should make a strong first impression and highlight the product’s features.
2. **Subscriber Admin Management Panel** — an interface for managing user subscriptions.
3. **Sign-up Form** — a simple form that allows users to register for the Resume Builder platform.

These three screens introduce Bootstrap components and design patterns that can be reused in later parts of the Resume Builder application.

> **Tip:** This Applied Class supports the first assessment item, the Design Document. As part of that assessment, you need to create HTML mockups. These screens give you a strong starting point for your mockups and for designing the broader SaaS application.

> **Note:** You are not required to use Bootstrap for your Design Document or final project. You may use other CSS frameworks such as Tailwind CSS or DaisyUI, or write custom CSS. However, you are not allowed to use commercial or open-source pre-built templates or themes.

---

## Benefits of Using Bootstrap 5

Bootstrap 5 provides several benefits when building a SaaS user interface:

- **Faster development:** Pre-designed components speed up UI construction.
- **Responsiveness:** Bootstrap helps pages look good on phones, tablets, and desktops.
- **Accessibility:** Bootstrap includes accessibility-friendly features and patterns.
- **Customization:** Components can be styled and adapted to match your product.
- **Consistency:** Bootstrap helps maintain a consistent look across browsers and devices.
- **Community support:** There are many examples, guides, and community resources.
- **Documentation:** Bootstrap has detailed and beginner-friendly documentation.

> **Note:** Responsiveness in web design means that a website adjusts its layout and presentation based on the device or screen size. Bootstrap 5 supports responsive design through its grid system, fluid containers, and media queries.

---

## Feel Free to Design and Customize Your Screens

As you build the three key screens for the Resume Builder SaaS, remember that this is a design activity. The examples in this lab are starting points, not fixed rules.

Keep these points in mind:

- **This is a design activity:** The goal is to learn how Bootstrap can help implement your design ideas.
- **Customization is encouraged:** Change layouts, colors, content, spacing, and components to suit your project.
- **Think about user experience and usability:** Consider how many steps it takes to complete a task, and whether labels and instructions are clear.
- **Be creative:** Use layout, components, icons, and spacing to make your project stand out.

---

# Getting Started with Bootstrap 5

## Step 1: Create a New Folder

Create a new folder on your computer or UQCloud Zone. For example:

```text
AppliedClass4_BootstrapUI
```

## Step 2: Open the Folder in VS Code

Open Visual Studio Code, then select:

```text
File > Open Folder
```

Choose the folder you created.

## Step 3: Create a Starter HTML File

Inside the folder, create a file named:

```text
bootstrap_starter.html
```

## Step 4: Add the Bootstrap Starter Code

Copy the following starter code into `bootstrap_starter.html`:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Bootstrap ScratchPad</title>

    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-sRIl4kxILFvY47J16cr9ZwB07vP4J8+LH7qKQnuqkuIAvNWLzeN8tE5YBujZqJLB" crossorigin="anonymous">

    <!-- Bootstrap Icons -->
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
  </head>
  <body>
    <h1>Welcome to the Bootstrap Starter File!</h1>

    <!-- Bootstrap JavaScript bundle -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/js/bootstrap.bundle.min.js" integrity="sha384-FKyoEForCGlyvwx9Hj09JcYn3nv7wiPVlz7YYwJrWVcXK/BmnVDxM+D2scQbITxI" crossorigin="anonymous"></script>
  </body>
</html>
```

> **Tip:** Anything in HTML between `<!--` and `-->` is a comment.

The line below is essential for responsive design:

```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```

It tells the browser to match the page width to the device screen width. This helps the page display correctly across different screen sizes.

A Content Delivery Network (CDN) is a globally distributed network of servers used to deliver files quickly. Using Bootstrap through a CDN is useful for prototyping because you can include Bootstrap’s CSS and JavaScript without downloading the files manually.

## Step 5: Preview the Web Page

After saving the file, open it in a browser. You can also install the **Live Preview** extension in VS Code to preview the HTML page directly inside the editor.

---

# Understanding Containers

Bootstrap’s `.container` class centers content horizontally and adds responsive padding.

> **Tip:** Example code for this section is provided in the `bootstrap_containers.html` file in the Applied Class resources.

## Standard Container

A standard container centers content and applies a maximum width depending on the viewport size.

```html
<div class="container">
  <h1>Hello, I'm styled by Bootstrap in a container!</h1>
  <div class="border p-3 mt-3">
    <p>This is a paragraph inside a div with a border and padding. Bootstrap's utility classes make it easy to add styles like borders and spacing.</p>
    <button class="btn btn-primary">Click Me!</button>
  </div>
</div>
```

## Fluid Container

A fluid container spans the full width of the viewport.

```html
<div class="container-fluid">
  <h1>Hello, I'm styled by Bootstrap in a fluid container!</h1>
  <div class="border p-3 mt-3">
    <p>This is a paragraph inside a div with a border and padding. Bootstrap's utility classes make it easy to add styles like borders and spacing.</p>
    <button class="btn btn-primary">Click Me!</button>
  </div>
</div>
```

---

# Exploring Bootstrap

A good way to learn Bootstrap is to explore its documentation and experiment with components.

Recommended areas to review:

- **Layout containers:** Learn how containers help structure responsive designs.
- **Typography:** Learn how Bootstrap styles headings, paragraphs, and text alignment.
- **Buttons:** Learn how to style user actions.
- **Cards:** Learn how to group content and actions in reusable blocks.

Bootstrap documentation includes code snippets that can be copied directly into your starter file. After copying a snippet, save your HTML file and refresh the browser to see the component.

## Example: Bootstrap Components

The `bootstrap_components.html` file contains an example like this:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Bootstrap ScratchPad</title>

    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-sRIl4kxILFvY47J16cr9ZwB07vP4J8+LH7qKQnuqkuIAvNWLzeN8tE5YBujZqJLB" crossorigin="anonymous">

    <!-- Bootstrap Icons -->
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
  </head>
  <body>
    <div class="container border p-3 mt-3">
      <!-- Typography Example -->
      <h1>Heading H1</h1>
      <h2>Heading H2</h2>
      <h3>Heading H3</h3>
      <p>This paragraph demonstrates Bootstrap's default typography. It's designed for excellent readability across devices.</p>
      <p class="text-center">This text will be centered.</p>

      <hr>

      <!-- Buttons Example -->
      <h2>Buttons</h2>
      <button type="button" class="btn btn-primary">Primary Button</button>
      <button type="button" class="btn btn-secondary">Secondary Button</button>

      <hr>

      <!-- Card Example -->
      <h2>Card Component</h2>
      <div class="card" style="width: 18rem;">
        <img src="https://dummyimage.com/150" class="card-img-top" alt="Describe the image">
        <div class="card-body">
          <h5 class="card-title">Card Title</h5>
          <p class="card-text">Some quick example text to build on the card title and make up the bulk of the card's content.</p>
          <a href="#" class="btn btn-primary">Go somewhere</a>
        </div>
      </div>
    </div>

    <!-- Bootstrap JavaScript bundle -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/js/bootstrap.bundle.min.js" integrity="sha384-FKyoEForCGlyvwx9Hj09JcYn3nv7wiPVlz7YYwJrWVcXK/BmnVDxM+D2scQbITxI" crossorigin="anonymous"></script>
  </body>
</html>
```

## Combining Bootstrap Classes

Bootstrap allows you to combine multiple classes on one element.

For example:

```html
<button type="button" class="btn btn-primary">Primary Button</button>
```

- `.btn` applies general button styling.
- `.btn-primary` applies Bootstrap’s primary color style.

---

# Using Icons

Bootstrap Icons is a separate icon library that works well with Bootstrap. The icons are SVG-based, so they remain crisp at different sizes.

To use Bootstrap Icons, include the stylesheet in your page’s `<head>` section:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
```

Then add icons using `<i>` or `<span>` elements with classes such as:

```html
<i class="bi bi-search"></i>
```

## Example: Bootstrap Icons

The `bootstrap_icons.html` file contains an example like this:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Bootstrap ScratchPad</title>

    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-sRIl4kxILFvY47J16cr9ZwB07vP4J8+LH7qKQnuqkuIAvNWLzeN8tE5YBujZqJLB" crossorigin="anonymous">

    <!-- Bootstrap Icons -->
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
  </head>
  <body>
    <div class="container border p-3 mt-3">
      <h1>Bootstrap Icons</h1>

      <i class="bi bi-search"></i>
      <i class="bi bi-envelope"></i>
      <i class="bi bi-gear"></i>
      <i class="bi bi-heart"></i>
      <i class="bi bi-heart" style="color: red;"></i>
      <i class="bi bi-heart" style="font-size: 2rem;"></i>
    </div>

    <!-- Bootstrap JavaScript bundle -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/js/bootstrap.bundle.min.js" integrity="sha384-FKyoEForCGlyvwx9Hj09JcYn3nv7wiPVlz7YYwJrWVcXK/BmnVDxM+D2scQbITxI" crossorigin="anonymous"></script>
  </body>
</html>
```

---

# Building the Landing Page

The landing page is often the first contact between a product and potential users. It shapes the first impression, explains the product, and guides the user toward an action such as signing up.

The landing page requires:

- A navigation bar with links to Home and Login.
- A hero section.
- A list of product features.
- A sign-up or call-to-action button.
- A footer.

[Figure: Resume Builder Landing Page]

[Figure: Resume Builder Landing Page on a Smaller Screen]

The `screens/landing_page.html` file contains the following example:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Bootstrap ScratchPad</title>

    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-sRIl4kxILFvY47J16cr9ZwB07vP4J8+LH7qKQnuqkuIAvNWLzeN8tE5YBujZqJLB" crossorigin="anonymous">

    <!-- Bootstrap Icons -->
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
  </head>
  <body>
    <header>
      <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
          <a class="navbar-brand" href="#">ResumeBuilder</a>
          <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
            <span class="navbar-toggler-icon"></span>
          </button>
          <div class="collapse navbar-collapse" id="navbarNav">
            <ul class="navbar-nav ms-auto">
              <li class="nav-item">
                <a class="nav-link active" href="#">Home</a>
              </li>
              <li class="nav-item">
                <a class="nav-link" href="#">Login</a>
              </li>
            </ul>
          </div>
        </div>
      </nav>
    </header>

    <main>
      <section class="py-5 bg-light">
        <div class="container">
          <div class="row">
            <div class="col-lg-6">
              <h1 class="display-4">Create Professional Resumes Effortlessly</h1>
              <p class="lead">ResumeBuilder simplifies the process of creating stunning resumes that stand out.</p>
              <a href="#" class="btn btn-primary btn-lg mb-3 mb-lg-0">Get Started</a>
            </div>
            <div class="col-lg-6">
              <img src="resumebuilder.png" alt="ResumeBuilder Screenshot" class="img-fluid rounded shadow">
            </div>
          </div>
        </div>
      </section>

      <section class="py-5">
        <div class="container">
          <h2 class="text-center mb-4">Key Features</h2>
          <div class="row">
            <div class="col-lg-4 mb-4">
              <div class="card">
                <div class="card-body">
                  <h4 class="card-title">Customizable Templates</h4>
                  <p class="card-text">Choose from a variety of professionally designed resume templates.</p>
                </div>
              </div>
            </div>
            <div class="col-lg-4 mb-4">
              <div class="card">
                <div class="card-body">
                  <h4 class="card-title">Easy-to-Use Interface</h4>
                  <p class="card-text">Our intuitive interface makes it simple to create and edit your resume.</p>
                </div>
              </div>
            </div>
            <div class="col-lg-4 mb-4">
              <div class="card">
                <div class="card-body">
                  <h4 class="card-title">PDF & Word Downloads</h4>
                  <p class="card-text">Easily download your resume in PDF or Word format for sharing.</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>

    <footer class="bg-dark text-light py-4">
      <div class="container">
        <div class="row">
          <div class="col-md-6">
            <p>&copy; 2026 ResumeBuilder. All rights reserved.</p>
          </div>
          <div class="col-md-6 text-md-end">
            <a href="#" class="text-light me-3">Privacy Policy</a>
            <a href="#" class="text-light">Terms of Service</a>
          </div>
        </div>
      </div>
    </footer>

    <!-- Bootstrap JavaScript bundle -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/js/bootstrap.bundle.min.js" integrity="sha384-FKyoEForCGlyvwx9Hj09JcYn3nv7wiPVlz7YYwJrWVcXK/BmnVDxM+D2scQbITxI" crossorigin="anonymous"></script>
  </body>
</html>
```

---

# Building the Admin User Management Page

The Admin User Management Page is used by administrators to manage user information, permissions, and roles.

The page requires:

- A navigation bar with User Management and Logout links.
- A search bar for users.
- A table of users.
- Buttons to add, view, edit, or delete users.
- Pagination for long lists of users.

[Figure: Resume Builder Admin Page]

The `screens/admin_page.html` file contains the following example:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Bootstrap ScratchPad</title>

    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-sRIl4kxILFvY47J16cr9ZwB07vP4J8+LH7qKQnuqkuIAvNWLzeN8tE5YBujZqJLB" crossorigin="anonymous">

    <!-- Bootstrap Icons -->
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
  </head>
  <body>
    <header>
      <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
          <a class="navbar-brand" href="#">ResumeBuilder</a>
          <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
            <span class="navbar-toggler-icon"></span>
          </button>
          <div class="collapse navbar-collapse" id="navbarNav">
            <ul class="navbar-nav ms-auto">
              <li class="nav-item">
                <a class="nav-link" href="#">Home</a>
              </li>
              <li class="nav-item">
                <a class="nav-link active" href="#">User Management</a>
              </li>
              <li class="nav-item">
                <a class="nav-link" href="#">Logout</a>
              </li>
            </ul>
          </div>
        </div>
      </nav>
    </header>

    <main>
      <section class="py-5">
        <div class="container">
          <div class="d-flex justify-content-between align-items-center mb-4">
            <h2>User Management</h2>
          </div>
          <div class="row mb-4">
            <div class="col-md-6 mb-3 mb-lg-0">
              <div class="input-group">
                <input type="text" class="form-control" placeholder="Enter your search..." name="search">
                <button class="btn btn-primary" type="button">Search</button>
              </div>
            </div>
            <div class="col-md-6 text-md-end">
              <button class="btn btn-primary">Add New User</button>
            </div>
          </div>
          <table class="table table-striped">
            <thead>
              <tr>
                <th>User ID</th>
                <th>Username</th>
                <th>First Name</th>
                <th>Last Name</th>
                <th>Email</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>1</td>
                <td>lchen</td>
                <td>Liz</td>
                <td>Chen</td>
                <td>lchen@example.com</td>
                <td>
                  <button class="btn btn-sm btn-primary me-2 mb-1"><i class="bi bi-eye-fill"></i></button>
                  <button class="btn btn-sm btn-info me-2 mb-1"><i class="bi bi-pencil-fill"></i></button>
                  <button class="btn btn-sm btn-warning mb-1"><i class="bi bi-dash-circle-fill"></i></button>
                </td>
              </tr>
              <tr>
                <td>2</td>
                <td>janesmith</td>
                <td>Jane</td>
                <td>Smith</td>
                <td>janesmith@example.com</td>
                <td>
                  <button class="btn btn-sm btn-primary me-2 mb-1"><i class="bi bi-eye-fill"></i></button>
                  <button class="btn btn-sm btn-info me-2 mb-1"><i class="bi bi-pencil-fill"></i></button>
                  <button class="btn btn-sm btn-warning mb-1"><i class="bi bi-dash-circle-fill"></i></button>
                </td>
              </tr>
            </tbody>
          </table>
          <nav aria-label="Page navigation">
            <ul class="pagination justify-content-center">
              <li class="page-item disabled">
                <a class="page-link" href="#" tabindex="-1" aria-disabled="true">Previous</a>
              </li>
              <li class="page-item"><a class="page-link" href="#">1</a></li>
              <li class="page-item"><a class="page-link" href="#">2</a></li>
              <li class="page-item"><a class="page-link" href="#">3</a></li>
              <li class="page-item">
                <a class="page-link" href="#">Next</a>
              </li>
            </ul>
          </nav>
        </div>
      </section>
    </main>

    <footer class="bg-dark text-light py-4">
      <div class="container">
        <div class="row">
          <div class="col-md-6">
            <p>&copy; 2026 ResumeBuilder. All rights reserved.</p>
          </div>
          <div class="col-md-6 text-md-end">
            <a href="#" class="text-light me-3">Privacy Policy</a>
            <a href="#" class="text-light">Terms of Service</a>
          </div>
        </div>
      </div>
    </footer>

    <!-- Bootstrap JavaScript bundle -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/js/bootstrap.bundle.min.js" integrity="sha384-FKyoEForCGlyvwx9Hj09JcYn3nv7wiPVlz7YYwJrWVcXK/BmnVDxM+D2scQbITxI" crossorigin="anonymous"></script>
  </body>
</html>
```

---

# Building the Sign-up Form

The Sign-up Form is the first step in the user journey from visitor to registered user. In this Applied Class, the focus is only on using Bootstrap to style the form.

The Sign-up Form needs to collect:

- Username
- Password
- First name
- Last name
- Email address

It also needs a Register button.

[Figure: Resume Builder Sign-up Page]

The `screens/signup_page.html` file contains the following example:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Bootstrap ScratchPad</title>

    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-sRIl4kxILFvY47J16cr9ZwB07vP4J8+LH7qKQnuqkuIAvNWLzeN8tE5YBujZqJLB" crossorigin="anonymous">

    <!-- Bootstrap Icons -->
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
  </head>
  <body>
    <header>
      <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
          <a class="navbar-brand" href="#">ResumeBuilder</a>
          <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
            <span class="navbar-toggler-icon"></span>
          </button>
          <div class="collapse navbar-collapse" id="navbarNav">
            <ul class="navbar-nav ms-auto">
              <li class="nav-item">
                <a class="nav-link active" href="#">Home</a>
              </li>
              <li class="nav-item">
                <a class="nav-link" href="#">Login</a>
              </li>
            </ul>
          </div>
        </div>
      </nav>
    </header>

    <main>
      <section class="py-5">
        <div class="container">
          <div class="row justify-content-center">
            <div class="col-lg-6">
              <h2 class="text-center mb-4">Sign Up</h2>
              <form>
                <div class="mb-3">
                  <label for="username" class="form-label">Username</label>
                  <input type="text" class="form-control" id="username" required>
                </div>
                <div class="mb-3">
                  <label for="password" class="form-label">Password</label>
                  <input type="password" class="form-control" id="password" required>
                </div>
                <div class="mb-3">
                  <label for="firstname" class="form-label">First Name</label>
                  <input type="text" class="form-control" id="firstname" required>
                </div>
                <div class="mb-3">
                  <label for="lastname" class="form-label">Last Name</label>
                  <input type="text" class="form-control" id="lastname" required>
                </div>
                <div class="mb-3">
                  <label for="email" class="form-label">Email</label>
                  <input type="email" class="form-control" id="email" required>
                </div>
                <button type="submit" class="btn btn-primary">Register</button>
              </form>
            </div>
          </div>
        </div>
      </section>
    </main>

    <footer class="bg-dark text-light py-4">
      <div class="container">
        <div class="row">
          <div class="col-md-6">
            <p>&copy; 2026 ResumeBuilder. All rights reserved.</p>
          </div>
          <div class="col-md-6 text-md-end">
            <a href="#" class="text-light me-3">Privacy Policy</a>
            <a href="#" class="text-light">Terms of Service</a>
          </div>
        </div>
      </div>
    </footer>

    <!-- Bootstrap JavaScript bundle -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/js/bootstrap.bundle.min.js" integrity="sha384-FKyoEForCGlyvwx9Hj09JcYn3nv7wiPVlz7YYwJrWVcXK/BmnVDxM+D2scQbITxI" crossorigin="anonymous"></script>
  </body>
</html>
```

This template is a starting point for a registration page. Bootstrap classes are used to style the form and make it responsive.

---

# Challenge: Understanding Bootstrap Utility Classes (Optional)

> **Warning:** This is advanced and optional.

Bootstrap utility classes allow quick styling directly in HTML without writing custom CSS.

Common utility class groups include:

- **Spacing classes:** Control margin and padding. Example: `mt-3` for margin-top.
- **Color and background classes:** Example: `text-primary` or `bg-secondary`.
- **Typography classes:** Example: `text-center`, `fw-bold`, `fs-1` to `fs-6`.
- **Border classes:** Example: `border`, `border-0`, `border-primary`.

Example:

```html
<div class="card mx-auto my-5 p-3 shadow" style="width: 18rem;">
  <!-- Card content goes here -->
</div>
```

In this example:

- `mx-auto` centers the card horizontally.
- `my-5` adds vertical margin.
- `p-3` adds padding.
- `shadow` adds a subtle shadow.

Another example:

```html
<div class="container p-5 bg-light border">
  <p class="text-center text-primary">Welcome to Bootstrap!</p>
</div>
```

The `<div>` uses:

- `.container` for a centered fixed-width container.
- `.p-5` for padding.
- `.bg-light` for a light background.
- `.border` for a border.

The `<p>` uses:

- `.text-center` to center text.
- `.text-primary` to apply Bootstrap’s primary text color.

---

# Challenge: Layout in Bootstrap (Optional)

> **Warning:** This is advanced and optional.

Bootstrap’s grid system uses containers, rows, and columns to build responsive layouts.

## Grid Concepts

- `.container` or `.container-fluid` wraps the layout.
- `.row` creates a horizontal group of columns.
- `.col-*` classes define how much width each column uses.

Bootstrap’s grid is based on 12 columns.

For example:

```text
.col-md-6
```

This means that on medium screens and larger, the column spans 6 out of 12 units, or half the row.

## Column Classes

| Class pattern | Meaning |
|---|---|
| `.col` | Automatically sizes columns based on available space. |
| `.col-auto` | Sizes the column based on its content. |
| `.col-1` to `.col-12` | Sets an explicit width from 1 to 12 grid units. |
| `.col-{breakpoint}-{1-12}` | Sets column width from a specific breakpoint upward. |
| `.col-{breakpoint}-auto` | Uses content-based sizing from a specific breakpoint upward. |

## Example: Rows and Columns

The `bootstrap_columns.html` file contains an example like this:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Bootstrap ScratchPad</title>

    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-sRIl4kxILFvY47J16cr9ZwB07vP4J8+LH7qKQnuqkuIAvNWLzeN8tE5YBujZqJLB" crossorigin="anonymous">

    <!-- Bootstrap Icons -->
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
  </head>
  <body>
    <div class="container border p-3 mt-3">
      <h1>Rows and Columns</h1>

      <div class="row">
        <div class="col-sm-6 col-lg-4 border">.col-sm-6 .col-lg-4</div>
        <div class="col-sm-6 col-lg-4 border">.col-sm-6 .col-lg-4</div>
        <div class="col-sm-6 col-lg-4 border">.col-sm-6 .col-lg-4</div>
      </div>

      <div class="row">
        <div class="col-sm-6 col-lg-4 border">.col-sm-6 .col-lg-4</div>
        <div class="col-sm-6 col-lg-4 border">.col-sm-6 .col-lg-4</div>
        <div class="col-sm-6 col-lg-4 border">.col-sm-6 .col-lg-4</div>
      </div>
    </div>

    <!-- Bootstrap JavaScript bundle -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/js/bootstrap.bundle.min.js" integrity="sha384-FKyoEForCGlyvwx9Hj09JcYn3nv7wiPVlz7YYwJrWVcXK/BmnVDxM+D2scQbITxI" crossorigin="anonymous"></script>
  </body>
</html>
```

## How `.col-sm-6 col-lg-4 border` Behaves

| Screen size | Behavior |
|---|---|
| Extra small screens below 576px | Columns stack and take the full width. |
| Small to medium screens from 576px to below 992px | `.col-sm-6` applies, so each column takes half the row. |
| Large screens from 992px upward | `.col-lg-4` applies, so each column takes one-third of the row. |

The `border` class is not responsive; it simply adds a border around the element at all screen sizes.

---

# Additional Resources

- W3Schools Bootstrap 5 site
- Bootstrap examples and code snippets
- Bootstrap Forms documentation
- Bootstrap Icons documentation
- MDN HTML documentation

---

# Summary

In this Applied Class, you built three Bootstrap-based screens and practiced key UI design concepts.

You worked with:

- Bootstrap’s responsive design system.
- Utility classes.
- Containers.
- Cards.
- Buttons.
- Icons.
- Forms.
- Navigation bars.
- Tables.
- Pagination.
- Responsive grid layouts.

These skills help you create polished, responsive mockups for the Design Document and future Django templates.

---

# In the Next Applied Class

In the next Applied Class, you will be given time to complete your Design Document Assessment Item. Your demonstrator will support you during Applied Class time.

In Applied Class 6, you will learn how to build your own Admin panel to manage ResumeBuilder subscribers using CRUD functionality. You will also learn how to integrate Bootstrap into your Django base template.
