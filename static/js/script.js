document.addEventListener("DOMContentLoaded", () => {
  const body = document.body;
  const homeBtn = document.getElementById("home-btn");
  const settingsBtn = document.getElementById("settings-btn");
  const infoBtn = document.getElementById("info-btn");
  const closeInfoBtn = document.getElementById("close-info");

  const homePage = document.getElementById("home-page");
  const chatContainer = document.getElementById("chat-container");
  const chatMessages = document.getElementById("chat-messages");
  const chatForm = document.getElementById("chat-form");
  const chatInput = document.getElementById("chat-input");
  const infoOverlay = document.getElementById("info-overlay");

  // Sidebar: Home button
  homeBtn.addEventListener("click", () => {
    homePage.style.display = "block";
    chatContainer.style.display = "none";
    chatMessages.innerHTML = ""; // clear chat when going home
  });

  // Sidebar: Theme toggle
  settingsBtn.addEventListener("click", () => {
    body.classList.toggle("dark-mode");
    body.classList.toggle("light-mode");
  });

  // Sidebar: Info button
  infoBtn.addEventListener("click", () => {
    infoOverlay.style.display = "flex";
  });

  closeInfoBtn.addEventListener("click", () => {
    infoOverlay.style.display = "none";
  });

  // Chat form handler
  chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const userQuery = chatInput.value.trim();
    if (!userQuery) return;

    // Switch to chat container
    homePage.style.display = "none";
    chatContainer.style.display = "flex";

    // Display user bubble
    const userBubble = document.createElement("div");
    userBubble.classList.add("user-bubble");
    userBubble.textContent = userQuery;
    chatMessages.appendChild(userBubble);

    // Clear input
    chatInput.value = "";

    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;

    try {
      // Send request to backend
      const response = await fetch("/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ query: userQuery }),
      });

      const data = await response.json();

      const aiBubble = document.createElement("div");
      aiBubble.classList.add("ai-bubble");

       if (data.products && data.products.length > 0) {
          const intro = document.createElement("p");
          intro.textContent = "Here are some products:";
          aiBubble.appendChild(intro);

          // Create horizontal scroll container
          const productContainer = document.createElement("div");
          productContainer.classList.add("product-card-container"); // new class
          aiBubble.appendChild(productContainer);

          data.products.forEach((product) => {
              const productCard = document.createElement("div");
              productCard.classList.add("product-card");

              productCard.innerHTML = `
                  <img src="${product.image_url}" alt="${product.product_name}">
                  <h4>${product.product_name}</h4>
                  <p><strong>Price:</strong> $${product.price}</p>
                  <p><strong>Rating:</strong> ⭐ ${product.avg_rating} / 5</p>
                  <p>${product.sentiment_summary}</p>
                  <p><em>${product.recommendation}</em></p>
                  <a href="${product.product_url}" target="_blank">View Product</a>
              `;
              productContainer.appendChild(productCard);
        });
      } else if (data.message) {
        // Display normal chat message from agent1
        aiBubble.textContent = data.message;
      } else {
        aiBubble.textContent = "No products found for your query.";
      }

      chatMessages.appendChild(aiBubble);


      // Scroll to bottom
      chatMessages.scrollTop = chatMessages.scrollHeight;

    } catch (error) {
      console.error("Error fetching response:", error);

      const aiBubble = document.createElement("div");
      aiBubble.classList.add("ai-bubble");
      aiBubble.textContent = "Oops! Something went wrong. Please try again.";
      chatMessages.appendChild(aiBubble);
    }
  });
});
