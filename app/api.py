
"""HTTP API and Web Chat for the Customer Complaint & Refund Agent."""

import json

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field

load_dotenv()

from app.graph import build_graph
from app.tools.tickets import update_ticket_approval
from app.tracing import add_langfuse_callback

app = FastAPI(title="Customer Complaint & Refund Agent")
graph = build_graph()


class ChatIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=4000)


class ApproveIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    approve: bool


@app.get("/", response_class=HTMLResponse)
def web_chat():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Customer Support Agent</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f3f4f6;
                margin: 0;
                padding: 20px;
            }
            .container {
                max-width: 700px;
                margin: 30px auto;
                background: white;
                border-radius: 12px;
                padding: 20px;
                box-shadow: 0 2px 12px #00000015;
            }
            h2 { text-align: center; color: #222; }
            #messages {
                height: 400px;
                overflow-y: auto;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 12px;
                margin-bottom: 15px;
            }
            .message {
                padding: 10px 14px;
                margin: 8px 0;
                border-radius: 8px;
                max-width: 85%;
                white-space: pre-wrap;
                overflow-wrap: anywhere;
            }
            .user {
                background: #dbeafe;
                margin-left: auto;
            }
            .agent {
                background: #f1f1f1;
                margin-right: auto;
            }
            .approval {
                background: #fff4d6;
                padding: 15px;
                border-radius: 8px;
                margin-bottom: 12px;
            }
            input {
                width: 75%;
                padding: 12px;
                border: 1px solid #ccc;
                border-radius: 6px;
                box-sizing: border-box;
            }
            button {
                padding: 12px 16px;
                border: none;
                border-radius: 6px;
                background: #2563eb;
                color: white;
                cursor: pointer;
                margin: 4px;
            }
            button:disabled { opacity: 0.5; cursor: not-allowed; }
            .reject { background: #dc2626; }
            #status { color: #666; font-size: 13px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>Customer Support Agent</h2>
            <p>Ask questions about customers, orders, complaints and refunds.</p>

            <div id="messages">
                <div class="message agent">
                    Hello! How can I help you today?
                </div>
            </div>

            <div id="approval"></div>

            <form id="chatForm">
                <input
                    id="messageInput"
                    type="text"
                    placeholder="Type your message..."
                    maxlength="4000"
                    required
                >
                <button id="sendButton" type="submit">Send</button>
            </form>

            <p id="status"></p>
        </div>

        <script>
            const threadId =
                sessionStorage.getItem("agent_thread_id") || crypto.randomUUID();

            sessionStorage.setItem("agent_thread_id", threadId);

            const messages = document.getElementById("messages");
            const approval = document.getElementById("approval");
            const statusText = document.getElementById("status");
            const input = document.getElementById("messageInput");
            const sendButton = document.getElementById("sendButton");

            function addMessage(text, sender) {
                const div = document.createElement("div");
                div.className = "message " + sender;
                div.textContent = text;
                messages.appendChild(div);
                messages.scrollTop = messages.scrollHeight;
            }

            function showApproval(pendingAction) {
                approval.replaceChildren();

                if (!pendingAction) return;

                const box = document.createElement("div");
                box.className = "approval";

                const heading = document.createElement("strong");
                const description = document.createElement("p");
                const details = document.createElement("pre");

                if (pendingAction.type === "ticket_approval") {
                    heading.textContent = "Manager approval required";

                    description.textContent =
                        "Review the proposed complaint resolution for ticket " +
                        (pendingAction.ticket_id || "Unknown");

                    details.textContent = JSON.stringify({
                        ticket_id: pendingAction.ticket_id,
                        proposed_resolution:
                            pendingAction.proposed_resolution,
                        proposed_amount:
                            pendingAction.refund_coupon_amount,
                        warning:
                            "Approval records the decision only. No refund is processed."
                    }, null, 2);
                } else {
                    heading.textContent = "Human approval required";

                    description.textContent =
                        "The agent wants to perform: " +
                        (pendingAction.name || "an action");

                    details.textContent = JSON.stringify(
                        pendingAction.args || {},
                        null,
                        2
                    );
                }

                const approveButton = document.createElement("button");
                approveButton.textContent = "Approve";
                approveButton.onclick = () => handleApproval(true);

                const rejectButton = document.createElement("button");
                rejectButton.textContent = "Reject";
                rejectButton.className = "reject";
                rejectButton.onclick = () => handleApproval(false);

                box.append(
                    heading,
                    description,
                    details,
                    approveButton,
                    rejectButton
                );

                approval.appendChild(box);
            }

            async function handleApproval(approve) {
                statusText.textContent = "Processing approval...";

                const buttons = approval.querySelectorAll("button");
                buttons.forEach(button => button.disabled = true);

                try {
                    const response = await fetch("/approve", {
                        method: "POST",
                        headers: {"Content-Type": "application/json"},
                        body: JSON.stringify({
                            thread_id: threadId,
                            approve: approve
                        })
                    });

                    const data = await response.json();

                    if (!response.ok) {
                        throw new Error(
                            data.detail || "Approval request failed."
                        );
                    }

                    if (data.reply) {
                        addMessage(data.reply, "agent");
                    }

                    showApproval(data.pending_action);
                    statusText.textContent = "Ready.";
                } catch (error) {
                    statusText.textContent = error.message;
                    buttons.forEach(button => button.disabled = false);
                }
            }

            document.getElementById("chatForm").addEventListener(
                "submit",
                async function(event) {
                    event.preventDefault();

                    const message = input.value.trim();
                    if (!message) return;

                    addMessage(message, "user");
                    input.value = "";
                    sendButton.disabled = true;
                    statusText.textContent = "Agent is thinking...";

                    try {
                        const response = await fetch("/chat", {
                            method: "POST",
                            headers: {"Content-Type": "application/json"},
                            body: JSON.stringify({
                                thread_id: threadId,
                                message: message
                            })
                        });

                        const data = await response.json();

                        if (!response.ok) {
                            throw new Error(
                                data.detail || "Chat request failed."
                            );
                        }

                        if (data.reply) {
                            addMessage(data.reply, "agent");
                        }

                        showApproval(data.pending_action);
                        statusText.textContent = "Ready.";
                    } catch (error) {
                        addMessage("Error: " + error.message, "agent");
                        statusText.textContent = "Request failed.";
                    } finally {
                        sendButton.disabled = false;
                        input.focus();
                    }
                }
            );
        </script>
    </body>
    </html>
    """


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/chat")
def chat(body: ChatIn):
    config = {
        "configurable": {"thread_id": body.thread_id},
        "tags": ["day-15-api"],
        "metadata": {
            "channel": "web-chat",
            "operation": "chat",
        },
    }

    config = add_langfuse_callback(config)

    out = graph.invoke(
        {"messages": [HumanMessage(content=body.message)]},
        config,
    )

    return {
        "reply": out["messages"][-1].content,
        "pending_action": out.get("pending_action"),
    }


@app.post("/approve")
def approve(body: ApproveIn):
    config = {"configurable": {"thread_id": body.thread_id}}

    snapshot = graph.get_state(config)
    pending_action = snapshot.values.get("pending_action")

    if not pending_action:
        raise HTTPException(
            status_code=409,
            detail="There is no pending action requiring approval.",
        )

    if pending_action.get("type") == "ticket_approval":
        ticket_id = pending_action.get("ticket_id")

        if not ticket_id:
            raise HTTPException(
                status_code=400,
                detail="The pending ticket has no ticket ID.",
            )

        result = json.loads(
            update_ticket_approval(ticket_id, body.approve)
        )

        if result.get("status") != "updated":
            raise HTTPException(
                status_code=409,
                detail=result.get(
                    "message",
                    "The ticket decision could not be saved.",
                ),
            )

        graph.update_state(
            config,
            {"pending_action": None},
        )

        if body.approve:
            reply = (
                f"Ticket {ticket_id} was approved by the manager. "
                "The approval decision has been saved. "
                "No refund has been processed."
            )
        else:
            reply = (
                f"Ticket {ticket_id} was rejected by the manager. "
                "The rejection decision has been saved. "
                "No refund has been processed."
            )

        return {
            "reply": reply,
            "pending_action": None,
            "ticket": result.get("ticket"),
            "refund_processed": False,
        }

    if not body.approve:
        graph.update_state(
            config,
            {"pending_action": None},
        )

        return {
            "reply": "Okay, I won't do that.",
            "pending_action": None,
        }

    graph.update_state(
        config,
        {"approved": True},
        as_node="agent",
    )

    traced_config = add_langfuse_callback({
        **config,
        "tags": ["day-15-api", "human-approved"],
        "metadata": {
            "channel": "web-chat",
            "operation": "approved-action",
        },
    })

    out = graph.invoke(None, traced_config)

    return {
        "reply": out["messages"][-1].content,
        "pending_action": out.get("pending_action"),
    }
