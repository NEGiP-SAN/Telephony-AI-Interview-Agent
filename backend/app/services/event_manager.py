from asyncio import Queue
from collections import defaultdict
from uuid import UUID


class InterviewEventManager:
    def __init__(self):
        self.connections = defaultdict(set)
        self.latest_events = {}

    def subscribe(self, interview_id: UUID):
        queue = Queue()

        self.connections[interview_id].add(queue)

        return queue, self.latest_events.get(interview_id)

    def unsubscribe(self, interview_id: UUID, queue: Queue):
        self.connections[interview_id].discard(queue)

        if not self.connections[interview_id]:
            self.connections.pop(interview_id, None)

    def publish(self, interview_id: UUID, status: str):
        event = {
            "interview_id": str(interview_id),
            "status": status,
        }

        self.latest_events[interview_id] = event

        # put_nowait() adds the event to
        # the queue immediately without waiting
        for queue in self.connections[interview_id]:
            queue.put_nowait(event)


interview_events = InterviewEventManager()
