import multiprocessing
import random
import time

class producer(multiprocessing.Process):
    def __init__(self, queue):
        multiprocessing.Process.__init__(self)
        self.queue = queue

    def run(self) :
        for i in range(10):
            item = random.randint(0, 256)
            self.queue.put(item) 
            print ("Process Producer : item %d appended to queue %s"\
                   % (item,self.name))
            time.sleep(1)
            try:
                print ("The size of queue is %s" % self.queue.qsize())
            except NotImplementedError:  # qsize() is not available on macOS
                pass
        self.queue.put(None)  # sentinel: no more items will arrive
       
class consumer(multiprocessing.Process):
    def __init__(self, queue):
        multiprocessing.Process.__init__(self)
        self.queue = queue

    def run(self):
        while True:
            # get() blocks until an item arrives. Testing empty() instead is a
            # race: the consumer could quit before the producer had started.
            item = self.queue.get()
            if item is None:
                print("no more items")
                break
            print ('Process Consumer : item %d popped by %s \n'\
                   % (item, self.name))
            time.sleep(1.5)


if __name__ == '__main__':
        queue = multiprocessing.Queue()
        process_producer = producer(queue)
        process_consumer = consumer(queue)
        process_producer.start()
        process_consumer.start()
        process_producer.join()
        process_consumer.join()


        
        
         
