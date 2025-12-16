var socket = io();

function sendMessage() {
    let msg = document.getElementById("msg").value;
    if (msg.trim() === "") return;

    socket.send(msg);

    addMessage("You", msg);
    document.getElementById("msg").value = "";
}

socket.on("message", function(msg) {
    addMessage("Bot", msg);
});

function addMessage(sender, text) {
    let chatBox = document.getElementById("chat-box");
    let p = document.createElement("p");
    p.innerHTML = "<b>" + sender + ":</b> " + text;
    chatBox.appendChild(p);
    chatBox.scrollTop = chatBox.scrollHeight;
}
