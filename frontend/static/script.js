function getPrediction() {
  const loading = document.getElementById('loading');
  const resultDiv = document.getElementById('result');
  const btn = document.getElementById('predictBtn');

  const road = document.getElementById('road').value;
  const datetime = document.getElementById('datetime').value;
  const rainfall = document.getElementById('rainfall').value;

  // Validate datetime
  if (!datetime) {
    resultDiv.innerHTML = `<p style="color:red;">Please select a valid date and time.</p>`;
    return;
  }

  loading.style.display = 'block';
  resultDiv.innerHTML = '';
  btn.classList.add('loading');
  btn.disabled = true;

  fetch(`/api/predict?road=${encodeURIComponent(road)}&datetime=${encodeURIComponent(datetime)}&rainfall=${encodeURIComponent(rainfall)}`)
    .then(response => response.json())
    .then(data => {
      loading.style.display = 'none';
      btn.classList.remove('loading');
      btn.disabled = false;

      if (data.error) {
        resultDiv.innerHTML = `<p style="color:red;">${data.error}</p>`;
      } else {
        const formattedDate = new Date(data.datetime).toLocaleString();

        let congestionClass = '';
        switch (data.congestion_level?.toLowerCase()) {
          case 'low':
            congestionClass = 'congestion-low';
            break;
          case 'medium':
            congestionClass = 'congestion-medium';
            break;
          case 'high':
            congestionClass = 'congestion-high';
            break;
          default:
            congestionClass = '';
        }

        // Make road name readable
        const roadName = data.road.replace(/_/g, ' ');

        resultDiv.innerHTML = `
          <p><strong>Road:</strong> ${roadName}</p>
          <p><strong>Datetime:</strong> ${formattedDate}</p>
          <p><strong>Vehicle Count:</strong> ${data.vehicle_count}</p>
          <p><strong>Congestion Level:</strong> <span class="${congestionClass}">${data.congestion_level || 'Unknown'}</span></p>
        `;
      }
    })
    .catch(err => {
      loading.style.display = 'none';
      btn.classList.remove('loading');
      btn.disabled = false;
      resultDiv.innerHTML = `<p style="color:red;">Error fetching prediction.</p>`;
      console.error(err);
    });
}
