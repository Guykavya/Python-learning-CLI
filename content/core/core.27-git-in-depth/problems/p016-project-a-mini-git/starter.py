class MiniGit:
    def __init__(self):
        self.commits = {}            # id -> {"parents": [...], "files": {...}, "message": str}
        self.branches = {}           # name -> commit id
        self.head = "main"           # a branch name, or a commit id when detached
        self.reflog = []             # (commit id, what happened), newest last

    def current(self):
        return None

    def graph(self):
        return {}

    def commit(self, message, changes):
        pass

    def branch(self, name):
        pass

    def checkout(self, name):
        pass

    def merge(self, name):
        pass

    def reset_hard(self, target):
        pass

    def log(self):
        return []
