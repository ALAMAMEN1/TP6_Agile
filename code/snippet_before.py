    def add(self, title: str, priority: str = DEFAULT_PRIORITY) -> Task:
        """Create a task and return it."""
        title = title.strip()
        if not title:
            raise ValidationError("A task needs a non-empty title.")
        task = Task(id=self._next_id, title=title, priority=priority)
        self._register(task)
        return task

    def update(
        self,
        task_id: int,
        *,
        title: str | None = None,
        priority: str | None = None,
    ) -> Task:
        """Modify the title and/or the priority of an existing task."""
        task = self.get(task_id)
        if title is not None:
            title = title.strip()
            if not title:
                raise ValidationError("A task needs a non-empty title.")
            task.title = title
        if priority is not None:
            if priority not in PRIORITIES:
                raise ValidationError(f"Unknown priority: {priority!r}")
            task.priority = priority
        return task
