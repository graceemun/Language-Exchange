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

const RtcTokenBuilder = require("./src/RtcTokenBuilder2").RtcTokenBuilder;
const RtcRole = require("./src/RtcTokenBuilder2").Role;

// Get the value of the environment variable AGORA_APP_ID.
///const appId = "e41fd1a776814d8287c46e95a74b9f7b" ;
// Get the value of the environment variable AGORA_APP_CERTIFICATE.
//const appCertificate = "ad40e954e21b4a88a3245271502ae85a";
// Replace channelName with the name of the channel you want to join
//const channelName = "demo";
// Fill in your actual user ID
//const uid = "";
// Set streaming permissions
//const role = RtcRole.PUBLISHER;
// Token validity time in seconds
//const tokenExpirationInSecond = 3600;
// The validity time of all permissions in seconds
//const privilegeExpirationInSecond = 3600;
//console.log("App Id:", appId);
//console.log("App Certificate:", appCertificate);
//if (appId == undefined || appId == "" || appCertificate == undefined || appCertificate == "") {
  //console.log("Need to set environment variable AGORA_APP_ID and AGORA_APP_CERTIFICATE");
  //process.exit(1);
//}

const nocache = (req, resp, next) => {
    resp.header('Cache-Control', 'private, no-cache, no-store, must-revalidate');
    resp.header('Expires', '-1');
    resp.header('Pragma', 'no-cache');
    next();
  };

// Configuring express to use body-parser
// as middle-ware
app.set('host', '0.0.0.0');
app.use(bodyParser.urlencoded({ extended: false }));
app.use(bodyParser.json());
app.use('/static', express.static('static'));

app.use(cors({
    origin: 'https://4.155.206.53:5000',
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
    //const appId = "e41fd1a776814d8287c46e95a74b9f7b" ;
    
    const appId = "0f99b444904c4329b190c8b9ebcb09ec";

    // Get the value of the environment variable AGORA_APP_CERTIFICATE.
    //const appCertificate = "ad40e954e21b4a88a3245271502ae85a";
    const appCertificate = "1a3813d1af03442aab6117b8e99b8eec";
    const channelName = req.body.channelName; // Received from frontend
    //const uid = req.body.uid; // Received from frontend
    const uid = "0";
    const role = RtcRole.PUBLISHER;
    const tokenExpirationInSecond = 3600;
    const privilegeExpirationInSecond = 3600;

    if (appId == undefined || appId == "" || appCertificate == undefined || appCertificate == "") {
	    console.log("Need to set environment variable AGORA_APP_ID and AGORA_APP_CERTIFICATE");
	    process.exit(1);
    }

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
	//const token_generated = "007eJxTYGjhVV3s8PLKU7VoA8fMqTs+np0fnPyu9K+NS0TeljU6we4KDAZplpZJJiYmlgYmySbGRpZJhpYGyRZJlqlJyUkGlqnJzrNi0hsCGRksyyayMjJAIIjPwpCSmpvPwAAAQIMfAA==";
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
