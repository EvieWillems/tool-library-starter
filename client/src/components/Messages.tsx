


export default function Messages(props: {role: "user" | "agent", message: string}) {

    const { role, message } = props;


    return (
            <div>
                {role + ": " + message}
            </div>
    )

}