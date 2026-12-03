import { Message } from "../types"
import Messages from "./Messages"


export default function MessageList(props: {messageList: Message[]}) {

    const { messageList } = props;

    return (
        <ul>
            {messageList.map((message: Message) => (<Messages role={message.role} message={message.message}/>))}
        </ul>        
    );
}