# Smart Task Manager - Professional Task Management with Secure Authentication

## Overview

Smart Task Manager is a sophisticated web-based task management application that combines secure user authentication with an intuitive, modern interface. Built with Flask and enhanced with priority-based task organization, smooth animations, and responsive design, it offers users a professional-grade solution for personal productivity. The application features priority levels, overdue task detection, and smooth UX transitions that create an engaging and efficient task management experience.

## Recent Enhancements (August 21, 2025)

### New Features Added
- **Priority System**: Tasks now support Low, Medium, and High priority levels with visual indicators
- **Overdue Detection**: Automatic detection and highlighting of overdue tasks
- **Enhanced Animations**: Smooth fade-in animations for tasks, completion celebrations, and hover effects
- **Professional Color Scheme**: Updated to use modern colors (#2c3e50, #f5f7fa, #4CAF50) for a sophisticated look
- **Smart Task Ordering**: Tasks are automatically sorted by completion status, priority, and creation date
- **Improved Typography**: Added Poppins font for enhanced readability and modern appearance
- **Enhanced Button Interactions**: Added scaling and shadow effects on hover for better user feedback
- **Gmail OAuth Integration**: Users can now sign in seamlessly using their Gmail accounts with secure OAuth 2.0 authentication

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Web Framework Architecture
- **Flask-based MVC Pattern**: Uses Flask as the core web framework with a clear separation between models (SQLAlchemy), views (Jinja2 templates), and controllers (route handlers)
- **Blueprint-style Organization**: Routes are organized in a separate `routes.py` module and initialized through the application factory pattern
- **Application Factory**: The `create_app()` function provides a clean way to configure and initialize the Flask application with all its dependencies

### Database Architecture
- **SQLite with SQLAlchemy ORM**: Chosen for simplicity and zero-configuration deployment, making it ideal for single-user or small-scale deployments
- **Two-table Schema**: 
  - `User` table with secure password hashing using Werkzeug
  - `Task` table with foreign key relationship to users for data isolation
- **Cascade Deletion**: Tasks are automatically deleted when a user is removed, maintaining data integrity

### Authentication System
- **Session-based Authentication**: Uses Flask's secure session management to store only user ID and username
- **Werkzeug Password Security**: Implements industry-standard password hashing with `generate_password_hash` and `check_password_hash`
- **Access Control**: All task operations are scoped to the authenticated user through database foreign key relationships

### Frontend Architecture
- **Server-side Rendered Templates**: Uses Jinja2 templating engine with a base template for consistent layout
- **Bootstrap 5 Framework**: Provides responsive design and UI components for rapid development
- **Progressive Enhancement**: JavaScript adds smooth animations and interactions on top of fully functional server-rendered pages
- **Modern UI Components**: Integrates Feather Icons and Google Fonts (Inter) for a professional appearance

### Data Model Design
- **User Model**: Handles authentication credentials and user metadata with secure password storage
- **Task Model**: Contains title, notes, due dates, completion status, and timestamps for comprehensive task tracking
- **Relationship Mapping**: One-to-many relationship between users and tasks with proper foreign key constraints

## External Dependencies

### Core Framework Dependencies
- **Flask**: Web application framework providing routing, templating, and request handling
- **Flask-SQLAlchemy**: ORM integration for database operations with declarative model definitions
- **Werkzeug**: Security utilities for password hashing and session management

### Database
- **SQLite**: Embedded database engine requiring no separate server installation or configuration

### Frontend Libraries
- **Bootstrap 5**: CSS framework for responsive design and pre-built components
- **Feather Icons**: SVG icon library for consistent iconography throughout the application
- **Google Fonts (Inter)**: Modern typography for improved readability and professional appearance

### Development Tools
- **Python Logging**: Built-in logging for debugging and application monitoring
- **Flask Development Server**: Integrated development server with auto-reload capabilities