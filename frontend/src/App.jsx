import React, { useState } from "react";

function App() {
  const [outfit, setOutfit] = useState(null);
  const [loading, setLoading] = useState(false);

  const generateOutfit = async () => {
    try {
      setLoading(true);
      setOutfit(null); // clear previous outfit

      // Call backend route + prevent caching
      const response = await fetch("http://192.168.1.103:5000/generate?" + Date.now());
      const data = await response.json();

      if (response.ok) setOutfit(data);
      else console.error("Error from backend:", data);
    } catch (error) {
      console.error("Error generating outfit:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ textAlign: "center", marginTop: "40px", fontFamily: "sans-serif" }}>
      <h1>AI Outfit Recommender</h1>

      <button
        onClick={generateOutfit}
        style={{
          padding: "10px 20px",
          margin: "20px",
          backgroundColor: "#4a90e2",
          color: "white",
          border: "none",
          borderRadius: "8px",
          cursor: "pointer",
          fontSize: "16px"
        }}
      >
        {loading ? "Generating..." : "Generate Outfit"}
      </button>

      {outfit && (
        <div style={{ display: "flex", justifyContent: "center", gap: "20px", marginTop: "20px", flexWrap: "wrap" }}>
          {["shirt_url", "pant_url", "stole_url", "shoe_url"].map((key) => (
            <div key={key}>
              <h3 style={{ textTransform: "capitalize" }}>{key.replace("_url", "")}</h3>
              <img
                src={`http://192.168.1.103:5000${outfit[key]}`}
                alt={key}
                style={{ width: "200px", height: "auto", borderRadius: "10px" }}
              />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default App;
