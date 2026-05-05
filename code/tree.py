from typing import List, Optional, Tuple, Iterator


### B-tree ###
class BTreeNode:
    def __init__(self, leaf=True):
        self.leaf = leaf
        self.keys: List[int] = []
        self.rids: List[int] = []
        self.children: List["BTreeNode"] = []


class BTree:
    def __init__(self, d: int = 5):
        # d = max children per node
        if d < 3:
            raise ValueError("order d must be >= 3")
        self.d = d
        self.max_keys = d - 1
        self.min_children = (d + 1) // 2            # = ceil(d / 2)
        self.min_keys = self.min_children - 1       # = ceil(d / 2) - 1
        self.root = BTreeNode(leaf=True)
        self.n_splits = 0
        self.n_merges = 0
        self.n_redistributions = 0


    def search(self, key):
        """Top-down search; may stop at an internal node if the key is found there."""
        node = self.root
        while True:
            i = 0
            # find the child index to descend into
            while i < len(node.keys) and key > node.keys[i]:
                i += 1
            # found in internal node
            if i < len(node.keys) and node.keys[i] == key:
                return node.rids[i]
            # not found but reached leaf -> not found at all
            if node.leaf:
                return None
            # descend into child
            node = node.children[i]


    def range_query(self, lo, hi):
        """In-order traversal yielding (key, rid) for lo <= key <= hi."""
        yield from self._range(self.root, lo, hi)

    def _range(self, node, lo, hi):     # recursive in-order traversal
        i = 0
        while i < len(node.keys):
            if not node.leaf:
                yield from self._range(node.children[i], lo, hi) # visit left child
            if lo <= node.keys[i] <= hi:
                yield node.keys[i], node.rids[i]    # visit key
            i += 1
        if not node.leaf:
            yield from self._range(node.children[i], lo, hi)    # visit rightmost child


    def insert(self, key, rid):
        """Bottom-up insert: insert at leaf, then split overflowing nodes upward."""
        path: List[Tuple[BTreeNode, int]] = []
        node = self.root
        # Search first
        while not node.leaf:
            i = 0
            while i < len(node.keys) and key > node.keys[i]:
                i += 1
            if i < len(node.keys) and node.keys[i] == key:
                node.rids[i] = rid
                return
            path.append((node, i))
            node = node.children[i]

        # leaf insert (or duplicate key overwrite)
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        if i < len(node.keys) and node.keys[i] == key:
            node.rids[i] = rid
            return
        node.keys.insert(i, key)
        node.rids.insert(i, rid)

        # current node overflows -> split and propagate upward
        while len(node.keys) > self.max_keys:
            if not path:
                self._split_root(node)
                return
            parent, idx = path.pop()
            self._split_child(parent, idx)
            node = parent

    # function for spliting root
    def _split_root(self, root):
        """Create a new root with two children."""
        self.n_splits += 1
        new_root = BTreeNode(leaf=False)
        new_right = BTreeNode(leaf=root.leaf)
        # 'root' currently has max_keys+1 keys (one too many)
        n = len(root.keys)
        mid = n // 2

        new_right.keys = root.keys[mid + 1:]
        new_right.rids = root.rids[mid + 1:]
        if not root.leaf:
            new_right.children = root.children[mid + 1:]
            root.children = root.children[: mid + 1]

        new_root.keys = [root.keys[mid]]
        new_root.rids = [root.rids[mid]]
        new_root.children = [root, new_right]

        root.keys = root.keys[:mid]
        root.rids = root.rids[:mid]
        self.root = new_root

    # function for spliting child
    def _split_child(self, parent, idx):
        """Split an overflowing child into two siblings and push the median key up."""
        self.n_splits += 1
        full = parent.children[idx]
        new = BTreeNode(leaf=full.leaf)
        # full has (max_keys + 1) keys; median index splits roughly in half
        mid = len(full.keys) // 2

        new.keys = full.keys[mid + 1:]
        new.rids = full.rids[mid + 1:]
        if not full.leaf:
            new.children = full.children[mid + 1:]
            full.children = full.children[:mid + 1]

        parent.keys.insert(idx, full.keys[mid])
        parent.rids.insert(idx, full.rids[mid])
        parent.children.insert(idx + 1, new)

        full.keys = full.keys[:mid]
        full.rids = full.rids[:mid]


    def delete(self, key):
        """Top-down delete with rebalancing on the way down (no post-fixup needed)."""
        ok = self._delete(self.root, key)
        if len(self.root.keys) == 0 and not self.root.leaf:
            # root collapsed: replace it with its single remaining child
            self.root = self.root.children[0]
        return ok

    def _delete(self, node, key):
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1

        if i < len(node.keys) and node.keys[i] == key:  # found
            # leaf node
            if node.leaf:
                node.keys.pop(i)
                node.rids.pop(i)
                return True
            # internal node
            return self._delete_internal(node, i)

        if node.leaf:
            return False

        if len(node.children[i].keys) <= self.min_keys:
            # child is at the minimum and could underflow during recursion -> fill it first
            self._fill(node, i)
            if i > len(node.keys):
                i = len(node.keys)
        return self._delete(node.children[i], key)

    # function for deleting internal node key
    def _delete_internal(self, node, i):
        key = node.keys[i]
        left, right = node.children[i], node.children[i + 1]
        if len(left.keys) > self.min_keys:
            pk, pr = self._get_pred(left)
            node.keys[i], node.rids[i] = pk, pr
            return self._delete(left, pk)
        elif len(right.keys) > self.min_keys:
            sk, sr = self._get_succ(right)
            node.keys[i], node.rids[i] = sk, sr
            return self._delete(right, sk)
        else:
            self._merge(node, i)
            return self._delete(left, key)

    def _get_pred(self, node):
        while not node.leaf:
            node = node.children[-1]
        return node.keys[-1], node.rids[-1]

    def _get_succ(self, node):
        while not node.leaf:
            node = node.children[0]
        return node.keys[0], node.rids[0]

    def _fill(self, node, i):
        # left sibling has sufficient keys -> borrow from it
        if i > 0 and len(node.children[i - 1].keys) > self.min_keys:
            self._borrow_prev(node, i)
        # right sibling has sufficient keys -> borrow from it
        elif i < len(node.keys) and len(node.children[i + 1].keys) > self.min_keys:
            self._borrow_next(node, i)
        # both siblings have only min_keys -> merge with one sibling
        else:
            self._merge(node, i if i < len(node.keys) else i - 1)

    def _borrow_prev(self, node, i):
        self.n_redistributions += 1
        child, sib = node.children[i], node.children[i - 1]
        child.keys.insert(0, node.keys[i - 1])
        child.rids.insert(0, node.rids[i - 1])
        if not child.leaf:
            child.children.insert(0, sib.children.pop())
        node.keys[i - 1] = sib.keys.pop()
        node.rids[i - 1] = sib.rids.pop()

    def _borrow_next(self, node, i):
        self.n_redistributions += 1
        child, sib = node.children[i], node.children[i + 1]
        child.keys.append(node.keys[i])
        child.rids.append(node.rids[i])
        if not child.leaf:
            child.children.append(sib.children.pop(0))
        node.keys[i] = sib.keys.pop(0)
        node.rids[i] = sib.rids.pop(0)

    def _merge(self, node, i):
        self.n_merges += 1
        left, right = node.children[i], node.children[i + 1]
        left.keys.append(node.keys[i])
        left.rids.append(node.rids[i])
        left.keys.extend(right.keys)
        left.rids.extend(right.rids)
        if not left.leaf:
            left.children.extend(right.children)
        node.keys.pop(i)
        node.rids.pop(i)
        node.children.pop(i + 1)


    def stats(self):
        n_nodes, total_keys, height = 0, 0, 0

        def walk(n, depth):
            nonlocal n_nodes, total_keys, height
            n_nodes += 1
            total_keys += len(n.keys)
            height = max(height, depth)
            for c in n.children:
                walk(c, depth + 1)

        walk(self.root, 1)
        return {
            "n_nodes": n_nodes,
            "height": height,
            "total_keys": total_keys,
            "utilization": total_keys / (n_nodes * self.max_keys) if n_nodes else 0.0,
            "n_splits": self.n_splits,
            "n_merges": self.n_merges,
            "n_redistributions": self.n_redistributions,
        }


### B*-tree ###
class BStarTree(BTree):
    def __init__(self, d: int = 5):
        super().__init__(d)
        # Raise the minimum fill toward 2/3 capacity :
        # min_keys = ceil(2 * max_keys / 3)
        cap = self.max_keys
        target = (2 * cap + 2) // 3
        self.min_keys = max(1, min(target, cap - 1))

    # override insert: walk down with parent path so we can check siblings
    def insert(self, key, rid):
        """Bottom-up insert. On overflow, prefer redistribution; fall back to a 2-to-3 split."""
        path: List[Tuple[BTreeNode, int]] = []
        node = self.root
        # Search first
        while not node.leaf:
            i = 0
            while i < len(node.keys) and key > node.keys[i]:
                i += 1
            if i < len(node.keys) and node.keys[i] == key:
                node.rids[i] = rid
                return
            path.append((node, i))
            node = node.children[i]

        # leaf insert
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        if i < len(node.keys) and node.keys[i] == key:
            node.rids[i] = rid
            return
        node.keys.insert(i, key)
        node.rids.insert(i, rid)

        # resolve overflow bottom-up: redistribute first, else 2-to-3 split
        while len(node.keys) > self.max_keys:
            if not path:
                # the overflow reached the root: split root
                self._split_root(node)
                return
            parent, idx = path.pop()

            # 1) try redistribution with the LEFT sibling
            if idx > 0 and len(parent.children[idx - 1].keys) < self.max_keys:
                self._redistribute(parent, idx - 1, idx)
                return
            # 2) try redistribution with the RIGHT sibling
            if idx < len(parent.keys) and len(parent.children[idx + 1].keys) < self.max_keys:
                self._redistribute(parent, idx, idx + 1)
                return

            # 3) both siblings are also full -> 2-to-3 split with one of them
            if idx < len(parent.keys):
                self._split_2_to_3(parent, idx)
            else:
                self._split_2_to_3(parent, idx - 1)
            node = parent

    # function for spliting root
    def _split_root(self, root):
        self.n_splits += 1
        new_root = BTreeNode(leaf=False)
        new_right = BTreeNode(leaf=root.leaf)
        mid = len(root.keys) // 2

        new_right.keys = root.keys[mid + 1:]
        new_right.rids = root.rids[mid + 1:]
        if not root.leaf:
            new_right.children = root.children[mid + 1:]
            root.children = root.children[:mid + 1]

        new_root.keys = [root.keys[mid]]
        new_root.rids = [root.rids[mid]]
        new_root.children = [root, new_right]

        root.keys = root.keys[:mid]
        root.rids = root.rids[:mid]
        self.root = new_root

    def _redistribute(self, parent, li, ri):
        """Even out keys between adjacent siblings parent.children[li], children[ri]."""
        self.n_redistributions += 1
        left, right = parent.children[li], parent.children[ri]
        sep_k, sep_r = parent.keys[li], parent.rids[li]

        keys = left.keys + [sep_k] + right.keys
        rids = left.rids + [sep_r] + right.rids
        kids = left.children + right.children if not left.leaf else []

        mid = len(keys) // 2
        left.keys, left.rids = keys[:mid], rids[:mid]
        parent.keys[li], parent.rids[li] = keys[mid], rids[mid]
        right.keys, right.rids = keys[mid + 1:], rids[mid + 1:]
        if not left.leaf:
            left.children = kids[:len(left.keys) + 1]
            right.children = kids[len(left.keys) + 1:]

    def _split_2_to_3(self, parent, li):
        """Merge the two adjacent siblings and partition into three nodes."""
        self.n_splits += 1
        left, right = parent.children[li], parent.children[li + 1]
        sep_k, sep_r = parent.keys[li], parent.rids[li]

        keys = left.keys + [sep_k] + right.keys
        rids = left.rids + [sep_r] + right.rids
        kids = left.children + right.children if not left.leaf else []

        n = len(keys)
        s1, s2 = n // 3, (2 * n + 1) // 3
        if s1 == s2:
            s2 = s1 + 1
        if s2 >= n:
            s2 = n - 1; s1 = s2 - 1

        mid = BTreeNode(leaf=left.leaf)
        new = BTreeNode(leaf=left.leaf)

        left.keys, left.rids = keys[:s1], rids[:s1]
        mid.keys, mid.rids = keys[s1 + 1:s2], rids[s1 + 1:s2]
        new.keys, new.rids = keys[s2 + 1:], rids[s2 + 1:]

        if not left.leaf:
            c1, c2 = len(left.keys) + 1, len(mid.keys) + 1
            left.children = kids[:c1]
            mid.children = kids[c1:c1 + c2]
            new.children = kids[c1 + c2:]

        parent.keys[li], parent.rids[li] = keys[s1], rids[s1]
        parent.keys.insert(li + 1, keys[s2])
        parent.rids.insert(li + 1, rids[s2])
        parent.children[li + 1] = mid
        parent.children.insert(li + 2, new)


### B+-tree ###
class BPlusInternal:
    def __init__(self):
        self.leaf = False
        self.keys: List[int] = []
        self.children: List = []


class BPlusLeaf:
    def __init__(self):
        self.leaf = True
        self.keys: List[int] = []
        self.rids: List[int] = []
        self.next: Optional["BPlusLeaf"] = None


class BPlusTree:
    def __init__(self, d: int = 5):
        if d < 3:
            raise ValueError("order d must be >= 3")
        self.d = d
        self.max_keys = d - 1
        self.min_keys = (d + 1) // 2 - 1            # = ceil(d / 2) - 1
        self.root = BPlusLeaf()
        self.n_splits = 0
        self.n_merges = 0
        self.n_redistributions = 0


    def _find_leaf(self, key):
        node = self.root
        while not node.leaf:
            i = 0
            while i < len(node.keys) and key >= node.keys[i]:
                i += 1
            node = node.children[i]
        return node


    def search(self, key):
        """Always descends to a leaf."""
        leaf = self._find_leaf(key)
        for k, r in zip(leaf.keys, leaf.rids):
            if k == key:
                return r
        return None

    def range_query(self, lo, hi):
        """Find the first leaf containing 'lo', then walk leaf.next pointers."""
        leaf = self._find_leaf(lo)
        while leaf is not None:
            for k, r in zip(leaf.keys, leaf.rids):
                if k < lo:
                    continue
                if k > hi:
                    return
                yield k, r
            leaf = leaf.next


    def insert(self, key, rid):
        path: List[Tuple[BPlusInternal, int]] = []
        node = self.root
        while not node.leaf:
            i = 0
            while i < len(node.keys) and key >= node.keys[i]:
                i += 1
            path.append((node, i))
            node = node.children[i]

        leaf: BPlusLeaf = node
        for idx, k in enumerate(leaf.keys):
            if k == key:
                leaf.rids[idx] = rid
                return
            if k > key:
                leaf.keys.insert(idx, key)
                leaf.rids.insert(idx, rid)
                break
        else:
            leaf.keys.append(key)
            leaf.rids.append(rid)

        if len(leaf.keys) > self.max_keys:
            self._split_leaf(leaf, path)

    def _split_leaf(self, leaf, path):
        """Leaf split: keep first half in 'leaf', move second half to 'new_leaf',
        link them via 'next', and COPY UP the smallest key of new_leaf to the parent."""
        self.n_splits += 1
        mid = len(leaf.keys) // 2
        new_leaf = BPlusLeaf()
        new_leaf.keys = leaf.keys[mid:]
        new_leaf.rids = leaf.rids[mid:]
        leaf.keys = leaf.keys[:mid]
        leaf.rids = leaf.rids[:mid]

        # maintain the leaf-level linked list
        new_leaf.next = leaf.next
        leaf.next = new_leaf

        self._insert_in_parent(leaf, new_leaf.keys[0], new_leaf, path)

    def _insert_in_parent(self, left, sep_key, right, path):
        if not path:
            new_root = BPlusInternal()
            new_root.keys = [sep_key]
            new_root.children = [left, right]
            self.root = new_root
            return
        parent, idx = path.pop()
        parent.keys.insert(idx, sep_key)
        parent.children.insert(idx + 1, right)
        # after insertion, parent may overflow -> split and propagate upward
        if len(parent.keys) > self.max_keys:
            self._split_internal(parent, path)

    def _split_internal(self, node, path):
        """Internal split: PUSH UP the middle key (no copy), unlike leaf splits."""
        self.n_splits += 1
        mid = len(node.keys) // 2
        push = node.keys[mid]
        new = BPlusInternal()
        new.keys = node.keys[mid + 1:]
        new.children = node.children[mid + 1:]
        node.keys = node.keys[:mid]
        node.children = node.children[:mid + 1]
        self._insert_in_parent(node, push, new, path)


    def delete(self, key):
        path: List[Tuple[BPlusInternal, int]] = []
        node = self.root
        while not node.leaf:
            i = 0
            while i < len(node.keys) and key >= node.keys[i]:
                i += 1
            path.append((node, i))
            node = node.children[i]

        leaf: BPlusLeaf = node
        for idx, k in enumerate(leaf.keys):
            if k == key:
                leaf.keys.pop(idx)
                leaf.rids.pop(idx)
                break
        else:
            return False

        if leaf is self.root:
            return True
        if len(leaf.keys) < self.min_keys:
            self._fix_leaf(leaf, path)
        return True

    def _fix_leaf(self, leaf, path):
        parent, idx = path[-1]
        # borrow left
        if idx > 0:
            left = parent.children[idx - 1]
            if len(left.keys) > self.min_keys:
                self.n_redistributions += 1
                leaf.keys.insert(0, left.keys.pop())
                leaf.rids.insert(0, left.rids.pop())
                parent.keys[idx - 1] = leaf.keys[0]
                return
        # borrow right
        if idx < len(parent.keys):
            right = parent.children[idx + 1]
            if len(right.keys) > self.min_keys:
                self.n_redistributions += 1
                leaf.keys.append(right.keys.pop(0))
                leaf.rids.append(right.rids.pop(0))
                parent.keys[idx] = right.keys[0]
                return
        # merge
        self.n_merges += 1
        if idx > 0:
            left = parent.children[idx - 1]
            left.keys.extend(leaf.keys)
            left.rids.extend(leaf.rids)
            left.next = leaf.next
            parent.keys.pop(idx - 1)
            parent.children.pop(idx)
        else:
            right = parent.children[idx + 1]
            leaf.keys.extend(right.keys)
            leaf.rids.extend(right.rids)
            leaf.next = right.next
            parent.keys.pop(idx)
            parent.children.pop(idx + 1)

        self._fix_internal(parent, path[:-1])

    def _fix_internal(self, node, path):
        if node is self.root:
            if len(node.keys) == 0:
                self.root = node.children[0]
            return
        if len(node.keys) >= self.min_keys:
            return

        parent, idx = path[-1]
        if idx > 0:
            left = parent.children[idx - 1]
            if len(left.keys) > self.min_keys:
                self.n_redistributions += 1
                node.keys.insert(0, parent.keys[idx - 1])
                node.children.insert(0, left.children.pop())
                parent.keys[idx - 1] = left.keys.pop()
                return
        if idx < len(parent.keys):
            right = parent.children[idx + 1]
            if len(right.keys) > self.min_keys:
                self.n_redistributions += 1
                node.keys.append(parent.keys[idx])
                node.children.append(right.children.pop(0))
                parent.keys[idx] = right.keys.pop(0)
                return

        self.n_merges += 1
        if idx > 0:
            left = parent.children[idx - 1]
            left.keys.append(parent.keys[idx - 1])
            left.keys.extend(node.keys)
            left.children.extend(node.children)
            parent.keys.pop(idx - 1)
            parent.children.pop(idx)
        else:
            right = parent.children[idx + 1]
            node.keys.append(parent.keys[idx])
            node.keys.extend(right.keys)
            node.children.extend(right.children)
            parent.keys.pop(idx)
            parent.children.pop(idx + 1)

        self._fix_internal(parent, path[:-1])


    def stats(self):
        n_nodes, total_keys, height = 0, 0, 0

        def walk(n, depth):
            nonlocal n_nodes, total_keys, height
            n_nodes += 1
            total_keys += len(n.keys)
            height = max(height, depth)
            if not n.leaf:
                for c in n.children:
                    walk(c, depth + 1)

        walk(self.root, 1)
        return {
            "n_nodes": n_nodes,
            "height": height,
            "total_keys": total_keys,
            "utilization": total_keys / (n_nodes * self.max_keys) if n_nodes else 0.0,
            "n_splits": self.n_splits,
            "n_merges": self.n_merges,
            "n_redistributions": self.n_redistributions,
        }


def make_tree(name: str, d: int):
    """Build a tree of the given kind, where d = max children per node."""
    name = name.lower()
    if name in ("btree", "b"):
        return BTree(d)
    if name in ("bstar", "b*"):
        return BStarTree(d)
    if name in ("bplus", "b+"):
        return BPlusTree(d)
    raise ValueError(f"unknown tree: {name}")