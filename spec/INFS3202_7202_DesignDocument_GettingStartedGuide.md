INFS3202/7202 – Web Information Systems

Design Document Assessment Item:
Getting Started Guide

Dr Aneesha Bakharia (Senior Lecturer, EECS)
Email: a.bakharia1@uq.edu.au

---

• Due Week 7, Tuesday 14 April, at 5pm
• Weighting = 18%
• The design document is a pre-project technical implementation document that presents a plan for the development of your chosen project.
• You will need include:
• Project Overview & Features; Technology Research; Accessibility; Security & References
• Comprehensive Database Relational Schema Diagram
• HTML Mockups
(You can also submit a Django or Next.js project that implements the Mockups if you don’t want to repeat code for the overall layout. Functionality however is not required to be implemented)

Design Document Assessment Item

---

Design Document – Assessment Item

From Course Profile: https://course-profiles.uq.edu.au/course-profiles/INFS3202-21203-7620#assessment-detail-1

Paper/ Report/ Annotation, Project  
Design Document  
18%  
14/04/2026 5:00 pm

Design Document

Mode  
Product/ Artefact/ Multimedia, Written

Category  
Paper/ Report/ Annotation, Project

Weight  
18%

Due date  
14/04/2026 5:00 pm

Learning outcomes  
LO1, L02, L03, L05, L06, L07

Task description

1. The assignment is designed to test your ability to design and document a WIS, with a focus on the database, web user interface design, security and web accessibility.

2. Students will be able to select from one of three project topics. Students will be required to select ONLY ONE of the projects and author a comprehensive design document.

3. For students who have extensive experience in Web system development, you have the option to propose a new custom project topic. However, you must submit a project proposal by the end of Week 2 and seek pre-approval from the Course Coordinator.

Artificial Intelligence (AI) and Machine Translation (MT) are emerging tools that may support students in completing this assessment task. Students may appropriately use AI and/or MT in completing this assessment task. Students must clearly reference any use of AI or MT in each instance. A failure to reference generative AI or MT use may constitute student misconduct under the Student Code of Conduct.

---

• Due Week 7, Tues 14 April, at 5pm
• Weighting = 18%

Design Document Assessment Item

---

# Step 1: Choose a Project – Standard Projects

Table 1: Available Project Options

## EventNow
EventNow is a cloud-based event management platform designed for conferences, meetups, and professional gatherings. Event organisers can sign-up, create a website for an event, schedule event sessions and allow attendees to register.

Main Features:
- Event Creation: Event organisers sign up and can create websites to promote an event.
- Session Scheduling: Allows for the creation and scheduling of multiple session tracks.
- Event Registration: Provide a registration form with session selection.
- Registration Tracking: Tracks event registration and session capacity.

## TrainForge
TrainForge is a SaaS platform that empowers personal trainers to design, deliver, and track personalised fitness programs for their clients. Personal trainers can add clients, develop exercise plans, schedule in-person consultations and track progress.

Main Features:
- Personal Trainer Signup: Allow Personal Trainers to sign-up to the platform.
- Personal Training Plans: Add client information, goals and preferred appointment times. Create personalized training plans with exercise descriptions and repetitions.
- Appointment Scheduling: Schedule appointments and display on a Calendar.
- Progress Tracking: Track and monitor client progress.

## ResearchDoc
ResearchDoc is a modern research management platform that enables individuals to conduct literature reviews and product/service comparisons. Allows users to upload papers, create summaries of research papers and compare products/services on a searchable platform.

Main Features:
- Digit Research Projects: Create research projects.
- Project Resources: Upload papers and links.
- Research Writing: Allow for research summaries with citations and product comparison tables to be created.
- Full-Text Search: Allow resources to be searched.

---

# Step 1: Choose a Project – Custom Project

• Submit an idea for a custom project before end of Week 2 for Course Coordinator approval
• Your proposed functionality will be mapped to the Rubric
• Your proposed project must be equivalent in scope to the Standard projects

Custom Project
- You must submit a proposal for a project idea for a SaaS platform.
- You must submit your project idea proposal to the Course Coordinator (Aneesha) via email (INFS3202@eecs.uq.edu.au) by the end of Week 2. Once approved you will receive a customized rubric to ensure your project matches the required complexity and effort.
- You can decide if you want to make the project idea available to other students.

---

# Step 2: Review the Required Functionality

Table 1: Available Project Options

## EventNow
EventNow is a cloud-based event management platform designed for conferences, meetups, and professional gatherings. Event organisers can sign-up, create a website for an event, schedule event sessions and allow attendees to register.

Main Features:
- Event Creation: Event organisers sign up and can create websites to promote an event.
- Session Scheduling: Allows for the creation and scheduling of multiple session tracks.
- Event Registration: Provide a registration form with session selection.
- Registration Tracking: Tracks event registration and session capacity.

## TrainForge
TrainForge is a SaaS platform that empowers personal trainers to design, deliver, and track personalised fitness programs for their clients. Personal trainers can add clients, develop exercise plans, schedule in-person consultations and track progress.

Main Features:
- Personal Trainer Signup: Allow Personal Trainers to sign-up to the platform.
- Personal Training Plans: Add client information, goals and preferred appointment times. Create personalized training plans with exercise descriptions and repetitions.
- Appointment Scheduling: Schedule appointments and display on a Calendar.
- Progress Tracking: Track and monitor client progress.

## ResearchDoc
ResearchDoc is a modern research management platform that enables individuals to conduct literature reviews and product/service comparisons. Allows users to upload papers, create summaries of research papers and compare products/services on a searchable platform.

Main Features:
- Digit Research Projects: Create research projects.
- Project Resources: Upload papers and links.
- Research Writing: Allow for research summaries with citations and product comparison tables to be created.
- Full-Text Search: Allow resources to be searched.

---

# Step 3: Plan your Approach

• Lectures and Labs (practicals) from Week 1 - 5 will help you gain the skills to complete the assessment item. You need to work in parallel.

| Week | Lecture | Applied Classes |
|---|---|---|
| Week 1 | Course Overview & Intro to WIS | No Applied Class in Week 1 |
| Week 2 | Django MVC Framework Introduction (includes creating base templates, basic routing and views) | Applied Class 1: UQCloud, Nginx & VSCode Online |
| Week 3 | MVC 1 – Models & SQL Databases (includes databases recap, Django Object Relational Models (ORM) and MySQL) | Applied Class 2: Your First Django Project |
| Week 4 | MVC 2 – Creating CRUD Applications (Includes Full Text Search & UI prototyping with CSS Libraries) | Applied Class 3: Databases and Models |
| Week 5 | MVC 3 – Advanced topics (File uploads, caching, sessions, authentication & authorisation and testing) | Applied Class 4: Designing UI’s with CSS Frameworks |
| Week 6 | Public Holiday (No Lecture) | Applied Class 5: Work on Design Document Assessment Item |

---

# Database Design Tips

• https://kroki.io/ and https://dbdiagram.io/ supports DBML which provides a quick way to convert text definitions of tables to a diagram
• Remember that your database is for a SaaS product with multiple users!
• You can also use Django Models to create your tables and then include the database schema diagram
• Note this is the relational schema of a database that shows the tables, fields, their types and how the tables relate to each other. This is not a conceptual model.

---

# FAQ

• Why HTML Mockups?  
Why not just graphic mockups or hand drawn mockups?  
The main reason is that the assignment is due half-way through the semester. We would like you to be up to have the HTML so that you can then just implement the HTML in Django Templates for your project. This does not mean that you don’t need to go through a design process, which may involve using graphics.

• Can I use Django base templates or Next.js _layout files?  
Yes. Just make sure you deploy your app and submit with a Readme.md file with details on how to access each of your screens. We don’t expect anything to be functional – there are no marks for this in the Design Document.

• Can I implement the project in another web framework other than Django or Next.js?  
No. For support purposes we have restricted the frameworks being used to two. Some of the questions in the exam will be related to Python and Django.

---

# General Tips

• Check for FAQ updates. All good questions that students ask are added to the FAQ.
• If uncertain, please email the Course Coordinator or post on the Forum. We try to have a very responsive reply time.

---

Q&A

---

Thank you
