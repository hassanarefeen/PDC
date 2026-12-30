import logging
import threading
import time
import random
from collections import deque

LOG_FORMAT = '%(asctime)s %(threadName)-17s %(levelname)-8s %(message)s'
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)

items = deque()
item_ready = threading.Event()
finished = threading.Event()


class Consumer(threading.Thread):

    def run(self):
        while True:
            item_ready.wait()
            # Clear before draining: an item added after this line sets the
            # event again, so it cannot be missed.
            item_ready.clear()
            # Read this before draining: once it is set, no item can follow.
            last_round = finished.is_set()
            while items:
                item = items.popleft()
                logging.info('Consumer notify: {} popped by {}'
                             .format(item, self.name))
            if last_round:
                return


class Producer(threading.Thread):

    def run(self):
        for i in range(5):
            time.sleep(2)
            item = random.randint(0, 100)
            items.append(item)
            logging.info('Producer notify: item {} appended by {}'
                         .format(item, self.name))
            item_ready.set()
        finished.set()
        item_ready.set()  # wake the consumer so that it can exit


if __name__ == "__main__":
    t1 = Producer()
    t2 = Consumer()

    t1.start()
    t2.start()

    t1.join()
    t2.join()
