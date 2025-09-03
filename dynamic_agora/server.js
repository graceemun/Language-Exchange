// Requiring in-built https for creating
// https server
const https = require("https");

// Express for handling GET and POST request
const cors = require('cors');
const express = require("express");
//const app = express('/static', express.static('static'));
const app = express();
// Requiring file system to use local files
const fs = require("fs");

// Parsing the form of body to take
// input from forms
const bodyParser = require("body-parser");
const request = require("request");

const options = {
    key: fs.readFileSync("./server.key"),
    cert: fs.readFileSync("./server.cert"),

}
//______________________________________________________________________
/*
const RtcTokenBuilder = require("./src/RtcTokenBuilder2").RtcTokenBuilder;
const RtcRole = require("./src/RtcTokenBuilder2").Role;

// Get the value of the environment variable AGORA_APP_ID.
const appId = "e41fd1a776814d8287c46e95a74b9f7b" ;
// Get the value of the environment variable AGORA_APP_CERTIFICATE.
const appCertificate = "ad40e954e21b4a88a3245271502ae85a";
// Replace channelName with the name of the channel you want to join
const channelName = "demo";
// Fill in your actual user ID
const uid = 123456;
// Set streaming permissions
const role = RtcRole.PUBLISHER;
// Token validity time in seconds
const tokenExpirationInSecond = 3600;
// The validity time of all permissions in seconds
const privilegeExpirationInSecond = 3600;
console.log("App Id:", appId);
console.log("App Certificate:", appCertificate);
if (appId == undefined || appId == "" || appCertificate == undefined || appCertificate == "") {
  console.log("Need to set environment variable AGORA_APP_ID and AGORA_APP_CERTIFICATE");
  process.exit(1);
}


const nocache = (req, resp, next) => {
    resp.header('Cache-Control', 'private, no-cache, no-store, must-revalidate');
    resp.header('Expires', '-1');
    resp.header('Pragma', 'no-cache');
    next();
  };
*/

// Configuring express to use body-parser
// as middle-ware
app.set('host', '0.0.0.0');
app.use(bodyParser.urlencoded({ extended: false }));
app.use(bodyParser.json());
app.use('/static', express.static('static'));

/*
app.use(cors({
    origin: 'https://13.66.223.95:5000',
    methods: ['GET', 'POST'],
    credentials: true
}));



// Get request for root of the app
app.get("/", function (req, res) {
    // Sending index.html to the browser
    res.sendFile(path.join(__dirname, "index.html"));
});

app.post('/fetch_rtc_token', nocache, (req, res) => {
    console.log("Token generation request:", req.body);

    // Get the value of the environment variable AGORA_APP_ID.
    const appId = "e41fd1a776814d8287c46e95a74b9f7b" ;
    // Get the value of the environment variable AGORA_APP_CERTIFICATE.
    const appCertificate = "ad40e954e21b4a88a3245271502ae85a";
    const channelName = req.body.channelName; // Received from frontend
    const uid = req.body.uid; // Received from frontend
    const role = RtcRole.SUBSCRIBER;
    const tokenExpirationInSecond = 3600;
    const privilegeExpirationInSecond = 3600;

    try {
        const tokenWithUid = RtcTokenBuilder.buildTokenWithUid(
            appId,
            appCertificate,
            channelName,
            uid,
            role,
            tokenExpirationInSecond,
	    privilegeExpirationInSecond
        );
        console.log("Generated Token:", tokenWithUid);
        res.json({ token: tokenWithUid });
    } catch (error) {
        console.error("Error generating token:", error);
        res.status(500).json({ error: "Token generation failed" });
    }
});


https.createServer(options, app)
    .listen(5173, function (req, res) {
        console.log("Server started at port 5173");
    });

app.get('/home', function(req, res) {
    request('https://13.66.223.95:5173/fetch_rtc_token', function (error, response, body) {
        console.error('error:', error); // Print the error
        console.log('statusCode:', response && response.statusCode); // Print the response status code if a response was received
        console.log('body:', body); // Print the data received
        res.send(body); //Display the response on the website
      });
});
*/
