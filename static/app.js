document.querySelector("#prediction-form").addEventListener("submit", async (event) => {
  event.preventEventDefault?.();
  event.preventDefault();
  const button = event.currentTarget.querySelector("button");
  button.disabled = true;
  button.innerHTML = "Calculating...";
  try {
    const response = await fetch("/api/predict", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        team_1: document.querySelector("#team1").value,
        team_2: document.querySelector("#team2").value,
        venue: document.querySelector("#venue").value,
        toss_winner: document.querySelector("#tossWinner").value,
        toss_decision: document.querySelector("#tossDecision").value,
        season: 2025
      })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Prediction unavailable");
    const box = document.querySelector("#prediction-result");
    box.classList.remove("d-none");
    box.innerHTML = `<strong>${data.predicted_winner}</strong><br>
      <span>${document.querySelector("#team1").value}: ${(data.team_1_probability * 100).toFixed(1)}%</span><br>
      <small>${data.disclaimer}</small>`;
  } catch (error) {
    const box = document.querySelector("#prediction-result");
    box.classList.remove("d-none");
    box.textContent = error.message;
  } finally {
    button.disabled = false;
    button.innerHTML = 'Generate estimate <i class="bi bi-arrow-right"></i>';
  }
});
