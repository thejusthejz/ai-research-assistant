import { useState } from "react";
import axios from "axios";
import "./App.css";

function App() {

  const [question, setQuestion] = useState("");

  const [messages, setMessages] = useState([]);

  const askAI = async () => {

    if (!question) return;

    const userMessage = {
      type: "user",
      text: question
    };

    setMessages((prev) => [...prev, userMessage]);

    try {

      const res = await axios.get(
        "http://127.0.0.1:8000/chat",
        {
          params: {
            q: question
          }
        }
      );

      const aiMessage = {
        type: "ai",
        text: res.data.response
      };

      setMessages((prev) => [...prev, aiMessage]);

    } catch (error) {

      const errorMessage = {
        type: "ai",
        text: "Backend connection failed"
      };

      setMessages((prev) => [...prev, errorMessage]);
    }

    setQuestion("");
  };

  return (

    <div className="app">

      <div className="header">
        AI Research Assistant
      </div>

      <div className="chat-container">

        {messages.map((msg, index) => (

          <div
            key={index}
            className={`message ${msg.type}`}
          >
            {msg.text}
          </div>

        ))}

      </div>

      <div className="input-container">

        <input
          type="text"
          placeholder="Ask something..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />

        <button onClick={askAI}>
          Send
        </button>

      </div>

    </div>
  );
}

export default App;