
"use client";

import { useState, useEffect } from "react";

const API_BASE_URL = "https://wanderworld-nextjs.onrender.com";

export default function Home() {
  const [name, setName] = useState("");
  const [destination, setDestination] = useState("");
  const [message, setMessage] = useState("");
  const [loggedInUser, setLoggedInUser] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const savedUser = localStorage.getItem("wanderworldUser");

    if (savedUser) {
      setLoggedInUser(JSON.parse(savedUser));
    }
  }, []);

  function handleLogout() {
    localStorage.removeItem("wanderworldUser");
    setLoggedInUser(null);
  }

  const destinations = [
    {
      name: "Paris",
      country: "France",
      price: "₹45,000",
      image: "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=700"
    },
    {
      name: "Manali",
      country: "India",
      price: "₹12,000",
      image: "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=700"
    },
    {
      name: "Bali",
      country: "Indonesia",
      price: "₹35,000",
      image: "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=700"
    }
  ];

  async function handleBooking(e) {
    e.preventDefault();

    setMessage("");
    setLoading(true);

    try {
      const response = await fetch(
        `${API_BASE_URL}/bookings`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            name,
            destination
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Booking failed.");
      }

      setMessage(
        `Thank you ${name}! Your booking for ${destination} has been saved successfully. Booking ID: ${data.booking_id}`
      );

      setName("");
      setDestination("");

    } catch (error) {
      setMessage(error.message || "Unable to save booking. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <header className="header">
        <h2>WanderWorld</h2>

        <nav>
          <a href="#home">Home</a>
          <a href="#destinations">Destinations</a>
          <a href="#packages">Packages</a>
          <a href="#booking">Book Now</a>

          {loggedInUser ? (
            <button onClick={handleLogout}>Logout</button>
          ) : (
            <>
              <a href="/login">Login</a>
              <a href="/register" className="register-btn">
                Register
              </a>
            </>
          )}
        </nav>
      </header>

      <section className="hero" id="home">
        <div>
          {loggedInUser && (
            <h2 style={{ marginBottom: "15px" }}>
              Welcome, {loggedInUser.name}!
            </h2>
          )}

          <h1>Discover Your Next Adventure</h1>
          <p>
            Explore beautiful places and create unforgettable memories.
          </p>
          <a href="#destinations" className="btn">
            Explore Now
          </a>
        </div>
      </section>

      <section className="section" id="destinations">
        <h2>Popular Destinations</h2>

        <div className="cards">
          {destinations.map((place) => (
            <div className="card" key={place.name}>
              <img src={place.image} alt={place.name} />
              <h3>{place.name}</h3>
              <p>{place.country}</p>
              <strong>Starting from {place.price}</strong>
            </div>
          ))}
        </div>
      </section>

      <section className="section packages" id="packages">
        <h2>Our Travel Packages</h2>

        <div className="cards">
          <div className="package-card">
            <h3>Budget Trip</h3>
            <p>Affordable travel experiences.</p>
            <h3>₹10,000 onwards</h3>
          </div>

          <div className="package-card">
            <h3>Family Trip</h3>
            <p>Enjoy memorable moments with family.</p>
            <h3>₹25,000 onwards</h3>
          </div>

          <div className="package-card">
            <h3>Luxury Trip</h3>
            <p>Experience comfort and luxury.</p>
            <h3>₹50,000 onwards</h3>
          </div>
        </div>
      </section>

      <section className="section booking" id="booking">
        <h2>Book Your Trip</h2>

        <form onSubmit={handleBooking}>
          <input
            type="text"
            placeholder="Enter your name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
          />

          <select
            value={destination}
            onChange={(e) => setDestination(e.target.value)}
            required
          >
            <option value="">Select Destination</option>

            {destinations.map((place) => (
              <option key={place.name} value={place.name}>
                {place.name}
              </option>
            ))}
          </select>

          <button type="submit" disabled={loading}>
            {loading ? "Submitting..." : "Submit Booking"}
          </button>
        </form>

        {message && <p className="message">{message}</p>}
      </section>

      <footer>
        <p>© 2026 WanderWorld | Explore the World With Us</p>
      </footer>
    </main>
  );
}
