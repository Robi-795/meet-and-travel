# Meet & Travel - Travel Partner Finder

Ei project ta ekta Django based travel partner finding web app. User nijer travel plan create korte pare, onno user-er compatible trip khujte pare, join request pathate pare, request accept hole chat korte pare, ar trip sesh hole review dite pare.

## Project Summary

Project goal holo travelers der jonno ekta simple platform toiri kora jekhane:

- User account create/login/logout kora jay.
- Profile setup kora jay with name, bio, profile picture, travel preferences, and interests.
- Nijer travel plans manage kora jay.
- Destination, date, budget, interests er upor base kore partner match dekha jay.
- Onno kono travel plan-e join request pathano jay.
- Trip owner request accept/reject korte pare.
- Accepted request-er por dujon user-er moddhe private chat unlock hoy.
- Completed trip-er por review/rating deya jay.
- Alerts/notifications diye request, response, and unread message track kora jay.

## Tech Stack

- Backend: Django 5
- Database: SQLite
- Image handling: Pillow
- Frontend: Django templates, CSS, vanilla JavaScript
- Auth: Django built-in User authentication

## Main Apps

### 1. `accounts`

Ei app user account and profile related kaj handle kore.

Implemented kaj:

- Signup form banano hoyeche.
- Signup korar por user automatic login hoy.
- Django built-in login/logout use kora hoyeche.
- `Profile` model add kora hoyeche.
- User create hole signal diye profile auto-create/update hoy.
- Profile edit page add kora hoyeche.
- Profile picture upload support add kora hoyeche.
- Travel preferences and interests checkbox field hisebe rakha hoyeche.
- User rating summary profile page-e show kora hoy.

Important files:

- `accounts/models.py`
- `accounts/forms.py`
- `accounts/views.py`
- `accounts/urls.py`
- `templates/accounts/signup.html`
- `templates/accounts/profile.html`
- `templates/registration/login.html`

### 2. `trips`

Ei app travel plan create, update, delete, list, dashboard stats handle kore.

Implemented kaj:

- `TravelPlan` model toiri kora hoyeche.
- Destination, budget, start date, end date, trip type, description field add kora hoyeche.
- Budget negative na hote validation add kora hoyeche.
- End date start date-er age hole validation error deya hoy.
- Dashboard page add kora hoyeche.
- User-er total trips and upcoming trips stats show kora hoy.
- Travel plan list page add kora hoyeche.
- Create/update/delete workflow add kora hoyeche.
- Dashboard/list page theke modal diye AJAX create support add kora hoyeche.
- AJAX delete support add kora hoyeche.
- Destination, max budget, and trip date diye live filter add kora hoyeche.

Important files:

- `trips/models.py`
- `trips/forms.py`
- `trips/views.py`
- `trips/urls.py`
- `templates/dashboard.html`
- `templates/trips/plan_list.html`
- `templates/trips/plan_form.html`
- `templates/trips/_plan_modal.html`
- `templates/trips/_plan_card.html`

### 3. `matching`

Ei app partner matching, join request, notification, and review system handle kore.

Implemented kaj:

- Match list page add kora hoyeche.
- Nijer plan bad diye onno user-er plans match hisebe show kora hoy.
- Match score calculation add kora hoyeche.
- Match cards score onujayi sort hoy.
- Join request model add kora hoyeche.
- Ek user same trip-e duplicate request pathate parbe na.
- Trip owner incoming request accept/reject korte pare.
- User nijer sent requests track korte pare.
- Request accepted hole chat link show hoy.
- Review model add kora hoyeche.
- Trip sesh howar por review form show hoy.
- Rating 1 theke 5 er moddhe validate kora hoy.
- Same reviewer same user-ke same trip-er jonno ekbar review korte pare; pore update hoy.
- Notification endpoint add kora hoyeche.
- Request, accepted/rejected update, and unread message count notification-e show hoy.
- Mark all notifications read support add kora hoyeche.

Match score logic:

- Same destination: +40
- Date range overlap: +30
- Shared interest: +20
- Similar budget within 20 percent: +10
- Total possible score: 100

Important files:

- `matching/models.py`
- `matching/views.py`
- `matching/urls.py`
- `templates/matching/match_list.html`
- `templates/matching/join_requests.html`
- `templates/matching/_review_form.html`

### 4. `messaging`

Ei app accepted join request-er upor base kore private messaging handle kore.

Implemented kaj:

- `Message` model add kora hoyeche.
- Sudhu accepted join request-er participants chat korte pare.
- Sender and recipient same hote parbe na.
- Message trip owner and requester-er moddhei limited thake.
- Inbox page add kora hoyeche.
- Chat room page add kora hoyeche.
- Latest message and unread count inbox-e show hoy.
- Chat open korle unread messages read hoye jay.
- AJAX message send support add kora hoyeche.
- Chat feed polling add kora hoyeche, new message auto-load hoy.

Important files:

- `messaging/models.py`
- `messaging/views.py`
- `messaging/urls.py`
- `templates/messaging/inbox.html`
- `templates/messaging/chat.html`

## Frontend Work

Frontend er jonno custom CSS and vanilla JavaScript use kora hoyeche.

Implemented frontend kaj:

- Responsive base layout.
- Sticky navigation bar.
- Dashboard hero and quick action tiles.
- Reusable cards for plans, matches, requests, and chat threads.
- Modal based travel plan creation.
- Toast notification system.
- Client-side required field validation.
- Client-side date validation for travel plans.
- AJAX form handling with CSRF token.
- AJAX delete for plans.
- Live filtering for plans and matches.
- Profile image preview before upload.
- Notification dropdown.
- Notification polling every 15 seconds.
- Chat polling every 4 seconds.
- Empty states for blank lists.
- Mobile responsive layout.

Important files:

- `templates/base.html`
- `static/css/styles.css`
- `static/js/app.js`
- `static/img/profile-placeholder.svg`

## Admin Panel Work

Django admin-e main models register kora hoyeche.

Registered models:

- Profile
- TravelPlan
- JoinRequest
- Review
- Message

Admin panel-e list display, filter, and search fields add kora hoyeche jate data easily manage kora jay.

## Data Model Relationship

High-level relationship:

- `User` has one `Profile`
- `User` has many `TravelPlan`
- `TravelPlan` has many `JoinRequest`
- `JoinRequest` belongs to one requester and one travel plan
- Accepted `JoinRequest` can have many `Message`
- `Review` connects reviewer, reviewed user, and travel plan

Simple flow:

```text
User
  -> Profile
  -> TravelPlan
       -> JoinRequest
            -> Message
       -> Review
```

## User Workflow

### Step 1: Signup/Login

User `/accounts/signup/` page theke account create kore. Signup successful hole user automatic login hoy and dashboard-e redirect hoy.

Existing user `/accounts/login/` theke login korte pare.

### Step 2: Profile Setup

User `/accounts/profile/` page-e giye:

- Name update korte pare.
- Profile picture upload korte pare.
- Bio likhte pare.
- Travel preferences choose korte pare.
- Interests choose korte pare.
- Nijer rating summary dekhte pare.

Ei profile information matching score and public display-er jonno use hoy.

### Step 3: Travel Plan Create

User dashboard or `/plans/` page theke new travel plan create korte pare.

Required fields:

- Destination
- Budget
- Start date
- End date
- Trip type

Optional:

- Description

Validation:

- Budget minimum 0.
- End date start date-er age hote parbe na.

### Step 4: Plan Manage

User nijer plans:

- Dashboard-e upcoming list hisebe dekhte pare.
- `/plans/` page-e full list dekhte pare.
- Edit korte pare.
- Delete korte pare.
- Destination, budget, date diye filter korte pare.

### Step 5: Match Find

User `/matching/` page-e gele onno users-er travel plans dekhte pare.

System match score calculate kore:

- Same destination ache kina.
- Date overlap ache kina.
- Budget similar kina.
- Profile interests match kore kina.

Best score-er matches age show hoy.

### Step 6: Join Request Send

User kono matched trip-e `Request to join` click korle join request create hoy.

Rules:

- User nijer trip-e request korte parbe na.
- Same trip-e same requester duplicate request korte parbe na.

### Step 7: Owner Accept/Reject

Trip owner `/matching/requests/` page-e incoming requests dekhte pare.

Owner:

- Accept korte pare.
- Reject korte pare.

Accept hole requester-er jonno chat unlock hoy.

### Step 8: Chat

Accepted request-er participants `/messages/` inbox theke chat open korte pare.

Chat features:

- Message send.
- New message auto-load.
- Unread count.
- Chat open korle unread messages read hoye jay.

### Step 9: Review

Trip end date past/current hole accepted participants review dite pare.

Review rules:

- Rating 1-5 er moddhe hote hobe.
- User nijeke review korte parbe na.
- Same trip-e same reviewed user-er jonno duplicate review create hoy na; existing review update hoy.

### Step 10: Notifications

Navbar-er Alerts button diye user notification dekhte pare.

Notifications cover kore:

- New incoming join request.
- Sent request accepted/rejected.
- New unread message.

User `Mark read` diye notifications clear korte pare.

## Developer Workflow

### 1. Virtual environment create

```bash
python -m venv venv
```

Windows PowerShell:

```bash
venv\Scripts\Activate.ps1
```

### 2. Dependencies install

```bash
python -m pip install -r requirements.txt
```

### 3. Database migrations run

```bash
python manage.py migrate
```

### 4. Superuser create

```bash
python manage.py createsuperuser
```

### 5. Development server run

```bash
python manage.py runserver
```

Then browser-e open:

```text
http://127.0.0.1:8000/
```

### 6. Project check

```bash
python manage.py check
```

Latest check result:

```text
System check identified no issues (0 silenced).
```

## URL Map

Main user pages:

- `/` - Dashboard
- `/plans/` - Travel plan list
- `/plans/new/` - Create travel plan
- `/plans/<id>/edit/` - Edit travel plan
- `/plans/<id>/delete/` - Delete travel plan
- `/accounts/signup/` - Signup
- `/accounts/login/` - Login
- `/accounts/logout/` - Logout
- `/accounts/profile/` - Profile
- `/matching/` - Partner matches
- `/matching/requests/` - Incoming and sent join requests
- `/messages/` - Inbox
- `/messages/chat/<request_id>/` - Chat room
- `/admin/` - Django admin

AJAX/API style endpoints:

- `/matching/requests/send/<plan_id>/`
- `/matching/requests/<request_id>/respond/`
- `/matching/reviews/<request_id>/`
- `/matching/notifications/`
- `/matching/notifications/mark-read/`
- `/messages/chat/<request_id>/messages/`
- `/messages/chat/<request_id>/send/`

## Current Project Structure

```text
Meet & Travel/
  accounts/
  matching/
  messaging/
  trips/
  travel_partner_finder/
  templates/
  static/
  media/
  db.sqlite3
  manage.py
  requirements.txt
  README.md
```

## Important Notes

- Ei project currently development setup-e ache.
- `DEBUG = True` ache, production-er age false korte hobe.
- `SECRET_KEY` placeholder ache, production-er jonno environment variable use kora uchit.
- SQLite local database use hocche.
- Uploaded profile images `media/profiles/` folder-e store hoy.
- Static files `static/` folder-e ache.
- Ei folder currently Git repository hisebe initialize kora nei.

## Future Improvement Ideas

- Automated tests add kora.
- Production settings separate kora.
- Environment variable based secret/config setup kora.
- Better search/filter with backend query support.
- Pagination add kora.
- Real-time chat-er jonno WebSocket/Django Channels use kora.
- Email notifications add kora.
- Profile privacy controls add kora.
- Trip participant list add kora.
- Deployment guide add kora.
