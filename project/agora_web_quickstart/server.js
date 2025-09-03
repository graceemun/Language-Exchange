// Requiring in-built https for creating
// https server
const https = require("https");

// Express for handling GET and POST request

const express = require("express");
const app = express('/static', express.static('static'));
//const app = express();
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

const RtcTokenBuilder = require("./agora_web_quickstart/src/RtcTokenBuilder2.js").RtcTokenBuilder;
const RtcRole = require("./agora_web_quickstart/src/RtcTokenBuilder2.js").Role;

// Get the value of the environment variable AGORA_APP_ID.
const appId = "e41fd1a776814d8287c46e95a74b9f7b" ;
// Get the value of the environment variable AGORA_APP_CERTIFICATE.
const appCertificate = "ad40e954e21b4a88a3245271502ae85a";
// Replace channelName with the name of the channel you want to join
const channelName = "demo";
// Fill in your actual user ID
const uid = "";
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
// Generate Token
const tokenWithUid = RtcTokenBuilder.buildTokenWithUid(appId, appCertificate, channelName, uid, role, tokenExpirationInSecond, privilegeExpirationInSecond);
console.log("Token with int uid:", tokenWithUid);

// Configuring express to use body-parser
// as middle-ware
app.set('host', '0.0.0.0');
app.use(bodyParser.urlencoded({ extended: false }));
app.use(bodyParser.json());
// Get request for root of the app
app.get("/", function (req, res) {

    // Sending index.html to the browser
    res.sendFile(path.join(__dirname, "src", "index.html"));
});

https.createServer(options, app)
    .listen(5000, function (req, res) {
        console.log("Server started at port 5000");
    });


app.get('/home', function(req, res) {
    request('http://52.250.61.93:5000/flask', function (error, response, body) {
        console.error('error:', error); // Print the error
        console.log('statusCode:', response && response.statusCode); // Print the response status code if a response was received
        console.log('body:', body); // Print the data received
        res.send(body); //Display the response on the website
      });      
});
