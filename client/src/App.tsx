
import { useState } from "react";
import { Message, QuestionResponse } from "./types";
import MessageList from "./components/MessageList";
import { FormEvent } from "react";
import { apiPost } from "./api/client";

function App() {

  const [inputState, setInputState] = useState<string>('');
  const [messageListState, setMessageListState] = useState<Message[]>([])

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setMessageListState([...messageListState,{role:'user',message:inputState}]);
    const response = await apiPost<QuestionResponse>('/api/ask', inputState)
    setInputState("");
    if response {
      
    }
  }

  return (
    <div className="page">
      <h1>Neighbourhood Tool Library</h1>
      <MessageList messageList={messageListState}/>
      <form onSubmit={handleSubmit}>
        <label></label>
        <input 
        id="input"
        type="input"
        value={inputState}
        onChange={(e) => setInputState(e.target.value)}
        />
      </form>
    </div>
  );
}

export default App;