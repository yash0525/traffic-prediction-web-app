const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');
const axios = require('axios');

const app = express();
app.use(cors());
app.use(bodyParser.json());

let generatedOTP = '';

app.post('/send-otp', async (req, res) => {
  const phone = req.body.phone;
  generatedOTP = Math.floor(1000 + Math.random() * 9000).toString();

  const apiKey = 'FCGZcYusy4zWS8fdiHKJAp2qtajg1TklNLvexRM095nDUwQ3mP716zWUhrtfpnKvFGq0oJXyDVekRbcO'; // Replace this

  try {
    await axios.post('https://www.fast2sms.com/dev/bulkV2', {
      route: 'q',
      message: `Your OTP is ${generatedOTP}`,
      language: 'english',
      numbers: phone
    }, {
      headers: {
        'authorization': apiKey,
        'Content-Type': 'application/json'
      }
    });

    res.json({ success: true });
  } catch (error) {
    console.error(error.response?.data || error.message);
    res.json({ success: false });
  }
});

app.post('/verify-otp', (req, res) => {
  const userOTP = req.body.otp;
  if (userOTP === generatedOTP) {
    res.json({ success: true });
  } else {
    res.json({ success: false });
  }
});

app.listen(3000, () => {
  console.log('Server running on http://localhost:3000');
});
