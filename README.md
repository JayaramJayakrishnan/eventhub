# EventHub API

EventHub is a Django REST Framework API for managing events and reserving seats. 

## How to run the project

To run this project locally, follow these steps:

1. **Ensure Python is installed**
   Make sure you have Python 3.x installed on your machine.
   
2. **Setup virtual environment** (optional but recommended)
   ```bash
   python -m venv .venv
   ```
   Activate the virtual environment:
   * Windows: `.\.venv\Scripts\activate`
   * Mac/Linux: `source .venv/bin/activate`

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Run the development server**
   ```bash
   python manage.py runserver
   ```
   The API will be accessible at `http://127.0.0.1:8000/`.

## What each endpoint does

All endpoints use the base URL path: `/api/`

### Events (`/api/events/`)
- `GET /api/events/`: List all events. Supports optional query parameters for filtering:
  - `?status=upcoming` (Filters by event status)
  - `?venue=online` (Filters by venue)
- `POST /api/events/`: Create a new event.
- `GET /api/events/{id}/`: Retrieve the details of a specific event. Includes the computed `reservations_count` field.
- `PUT /api/events/{id}/`: Fully update a specific event.
- `PATCH /api/events/{id}/`: Partially update a specific event.
- `DELETE /api/events/{id}/`: Delete a specific event.

### Reservations (`/api/reservations/`)
- `GET /api/reservations/`: List all reservations. Supports optional query parameter:
  - `?event_id=1` (Filters reservations by a specific event ID)
- `POST /api/reservations/`: Create a new reservation for an event. The system automatically verifies that the event is upcoming/ongoing and that enough available seats remain.
- `GET /api/reservations/{id}/`: Retrieve details of a specific reservation.
- `PUT /api/reservations/{id}/`: Fully update a specific reservation.
- `PATCH /api/reservations/{id}/`: Partially update a specific reservation.
- `DELETE /api/reservations/{id}/`: Delete a specific reservation.
- `POST /api/reservations/{id}/cancel/`: **Custom endpoint** to cancel a reservation. This changes the status to "cancelled" and automatically frees up the previously reserved seats on the associated event.

## Design Decision


**Decision:** Keeping a stateful `available_seats` counter on the `Event` model and modifying it dynamically within atomic blocks, as opposed to calculating `available_seats` freshly every time via a SQL aggregation (Total Seats - Reserved Seats).

**Why:** Using atomic transactions during the reservation lifecycle (`ReservationSerializer.create` and the `ReservationViewSet.cancel` method) guarantees that the `available_seats` logic maintains data integrity without race conditions. While calculating available seats dynamically prevents any out-of-sync discrepancies, storing it explicitly is much more performant on high-reads. Since checking availability is frequent operations (event listings, detail pages), looking up a single integer column is heavily optimized compared to repeatedly aggregating across potentially thousands of `Reservation` rows per event. Atomic bounds ensure that creating or cancelling reservations updates this localized integer safely.

## Screenshots

Here are some examples of the API in action:

**Successful Reservation**
![Successful Reservation](assets/reservation_success.png)

**Overbooking Error**
![Overbooking Error](assets/over_booking_error.png)

**Successful Cancellation**
![Successful Cancellation](assets/cancellation_success.png)