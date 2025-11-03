// Variables
var messages = document.querySelector(".message-list");
var btn = document.querySelector(".btn");
var input = document.querySelector("input");

// Button/Enter Key
btn.addEventListener("click", sendMessage);
input.addEventListener("keyup", function (e) {
  // Use 'e.key' for modern, reliable key checking
  if (e.key === "Enter") {
    sendMessage();
  }
});
loadHistory();

// Messenger Functions
function sendMessage() {
  var msg = input.value;
  writeLine(`User: ${msg}`, "secondary");
  input.value = "";
  fetch("/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      message: msg,
    }),
  })
    .then((response) => response.json())
    .then((data) => addMessage(data, "primary"))
    .catch((error) => console.error("Error", error));
}
function addMessage(e, typeMessage = "secondary") {
  var msg = e.data ? JSON.parse(e.data) : e;
  writeLine(`${msg.FROM}: ${msg.MESSAGE}`, typeMessage);
}

function writeLine(text, typeMessage) {
  var message = document.createElement("li");
  message.classList.add("message-item", "item-" + typeMessage);
  message.innerHTML = text;
  messages.appendChild(message);
  messages.scrollTop = messages.scrollHeight;
}

function loadHistory() {
  fetch("/history")
    .then((response) => response.json())
    .then((data) => {
      for (let i = 0; i < data.length; i++) {
        if (data[i].role == "user") {
          writeLine(`${data[i].role}: ${data[i].content}`, "primary");
        } else {
          writeLine(`${data[i].role}: ${data[i].content}`, "secondary");
        }
      }
    })
    .catch((error) => console.error("Error : ", error));
}
