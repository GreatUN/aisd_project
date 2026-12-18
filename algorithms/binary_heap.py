class BinaryHeap:
    def __init__(self, values=None):
        self.heap = list(values) if values is not None else []
        self._build()

    def _build(self):
        for i in range(len(self.heap) // 2 - 1, -1, -1):
            self._sift_down(i)

    def _sift_up(self, index):
        while index > 0:
            parent = (index - 1) // 2
            if self.heap[parent] <= self.heap[index]:
                break
            self.heap[parent], self.heap[index] = self.heap[index], self.heap[parent]
            index = parent

    def _sift_down(self, index):
        size = len(self.heap)
        while True:
            smallest = index
            left = 2 * index + 1
            right = 2 * index + 2

            if left < size and self.heap[left] < self.heap[smallest]:
                smallest = left
            if right < size and self.heap[right] < self.heap[smallest]:
                smallest = right
            if smallest == index:
                break

            self.heap[index], self.heap[smallest] = self.heap[smallest], self.heap[index]
            index = smallest

    def push(self, value):
        self.heap.append(value)
        self._sift_up(len(self.heap) - 1)

    def peek(self):
        if not self.heap:
            raise IndexError("peek from an empty heap")
        return self.heap[0]

    def pop(self):
        if not self.heap:
            raise IndexError("pop from an empty heap")
        if len(self.heap) == 1:
            return self.heap.pop()

        minimum = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._sift_down(0)
        return minimum

    def __len__(self):
        return len(self.heap)
