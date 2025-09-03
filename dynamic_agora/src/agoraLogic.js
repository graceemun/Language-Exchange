//import AgoraRTC from "./static/AgoraRTC_N-4.22.2.js";
import AgoraRTC from "agora-rtc-sdk-ng";


let rtc = {
    localAudioTrack: null,
    localVideoTrack: null,
    client: null,
    //client: AgoraRTC.createClient({ mode: "rtc", codec: "vp8" }),
};

//rtc.client = AgoraRTC.createClient({ mode: "rtc", codec: "vp8" });

let options = {
    appId: "e41fd1a776814d8287c46e95a74b9f7b", // Your app ID
    channel: "demo",      // Channel name
    uid: Math.floor(Math.random() * 3000), 
    role: "host",  // User
    //key: fs.readFileSync("./agora_web_quickstart/server.key"),
    //cert: fs.readFileSync("./agora_web_quickstart/server.cert"),
}

function fetchToken(uid, channelName, tokenRole) {

    return new Promise(function (resolve) {
        axios.post('https://4.155.206.53:5173/fetch_rtc_token', {
            uid: uid,
            channelName: channelName,
            role: tokenRole
        }, {
            headers: {
                'Content-Type': 'application/json; charset=UTF-8'
            }
        })
            .then(function (response) {
                const token = response.data.token;
		console.log("TOKEN GENERATED", token);
                resolve(token);
            })
            .catch(function (error) {
                console.log(error);
            });
    })
}

// Initialize the AgoraRTC client
function initializeClient() {
    rtc.client = AgoraRTC.createClient({ mode: "rtc", codec: "vp8" });
    setupEventListeners();
}


// Handle remote user events
function setupEventListeners() {
    rtc.client.on("user-published", async (user, mediaType) => {
        await rtc.client.subscribe(user, mediaType);
        console.log("subscribe success");
	if (mediaType === "video") {
            displayRemoteVideo(user);
        }

        if (mediaType === "audio") {
            user.audioTrack.play();
        }
    });

    rtc.client.on("user-unpublished", (user) => {
        const remotePlayerContainer = document.getElementById(user.uid);
        remotePlayerContainer && remotePlayerContainer.remove();
    });
}

// Display remote video
function displayRemoteVideo(user) {
    const remoteVideoTrack = user.videoTrack;
    const remotePlayerContainer = document.createElement("div");
    remotePlayerContainer.id = user.uid.toString();
    remotePlayerContainer.textContent = `Remote user ${user.uid}`;
    remotePlayerContainer.style.width = "640px";
    remotePlayerContainer.style.height = "480px";
    document.body.append(remotePlayerContainer);
    remoteVideoTrack.play(remotePlayerContainer);
}

// Join a channel and publish local media
async function joinChannel() {
    let token = await fetchToken(options.uid, options.channel, options.role)
    await rtc.client.join(options.appId, options.channel, token, options.uid);
    await createAndPublishLocalTracks();
    displayLocalVideo();
    console.log("Publish success!");
}

// Publish local audio and video tracks
async function createAndPublishLocalTracks() {
    rtc.localAudioTrack = await AgoraRTC.createMicrophoneAudioTrack();
    rtc.localVideoTrack = await AgoraRTC.createCameraVideoTrack();
    await rtc.client.publish([rtc.localAudioTrack, rtc.localVideoTrack]);
}

// Display local video
function displayLocalVideo() {
    const localPlayerContainer = document.createElement("div");
    localPlayerContainer.id = options.uid;
    localPlayerContainer.textContent = `Local user ${options.uid}`;
    localPlayerContainer.style.width = "640px";
    localPlayerContainer.style.height = "480px";
    document.body.append(localPlayerContainer);
    rtc.localVideoTrack.play(localPlayerContainer);
}

// Start the basic call
function startBasicCall() {
    initializeClient();
    joinChannel();
    //setupButtonHandlers();
}

startBasicCall();
