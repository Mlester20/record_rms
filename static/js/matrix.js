// // Example: fetch data from backend or JSON
// // Replace this URL with your actual endpoint that returns sorted files info
// const DATA_URL = "/api/matrix-data"; // or a local JSON file

// async function fetchMatrixData() {
//   try {
//     const response = await fetch(DATA_URL);
//     const data = await response.json();

//     // Update cards
//     document.getElementById('sorted-week').innerText = data.sortedWeek;
//     document.getElementById('expired-month').innerText = data.expiredMonth;
//     document.getElementById('sorted-daily').innerText = data.sortedToday;
//     document.getElementById('user-visits').innerText = data.userVisits;

//     // Charts
//     new Chart(document.getElementById('daily-sorted-chart'), {
//       type: 'line',
//       data: {
//         labels: data.dailyLabels, // e.g., ['Mon','Tue','Wed',...]
//         datasets: [{
//           label: 'Daily Sorted Files',
//           data: data.dailySorted,
//           borderColor: '#4f46e5',
//           backgroundColor: 'rgba(79,70,229,0.2)',
//           fill: true,
//           tension: 0.3
//         }]
//       }
//     });

//     new Chart(document.getElementById('expired-month-chart'), {
//       type: 'bar',
//       data: {
//         labels: data.expiredLabels, // e.g., [1,2,3,...30]
//         datasets: [{
//           label: 'Expired Files',
//           data: data.expiredFiles,
//           backgroundColor: '#ef4444'
//         }]
//       }
//     });

//   } catch (err) {
//     console.error("Failed to load matrix data:", err);
//   }
// }

// // Run
// fetchMatrixData();
