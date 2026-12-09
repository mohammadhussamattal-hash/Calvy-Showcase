# Calvy

Calvy is an Arabic and English AI receptionist for small businesses. It handles customer questions, bookings and orders through web chat, WhatsApp and Instagram. Staff can follow the conversation in a shared inbox and take over when a request needs their judgment.

![Calvy’s English booking conversation and Arabic bakery conversation](docs/conversations.png)

*The Calvy chat interface with two scripted examples. The customer messages and replies are fictional.*

## Two conversations, two different decisions

In the appointment example, the customer asks for a time that is already taken. The receptionist offers another slot and waits for the customer to agree. It can confirm the appointment once the booking succeeds.

In the Arabic example, the customer wants a custom cake design. The assistant collects the date and party size, then hands the conversation to the bakery team. A staff member can discuss the design before committing to the order.

## How the pieces fit together

```mermaid
flowchart TD
    A["Web chat, WhatsApp or Instagram"] --> B["Conversation and business context"]
    B --> C{"What does the customer need?"}
    C -->|Information| D["Look up business details"]
    C -->|Booking or order| E["Check details and availability"]
    C -->|Staff judgment| F["Shared inbox"]
    E --> G{"Saved successfully?"}
    G -->|Yes| H["Confirm the result"]
    G -->|No| I["Explain the issue or ask for an alternative"]
```

The product uses React, Node.js and Supabase with PostgreSQL. The diagram summarizes the customer workflow. The production implementation stays private.

## Try a booking conflict locally

Two customers can see the same free appointment before either confirms. Calvy includes an integration test that sends two competing booking requests and expects exactly one success.

The [standalone demonstration](examples/booking_race.py) below illustrates that rule using two database connections. It uses Python and a temporary SQLite database so you can run it without an account, API key or network connection.

```sh
python3 examples/booking_race.py
```

The script checks that only one customer gets the slot, the other receives an unavailable result, and a different business can still book the same time. Either customer can win.

This example assumes fixed slots and one appointment per business per slot. Services with overlapping durations or multiple staff members need a richer availability model.
