package main

// The translator, part 5: walking through a set in the order the Python original does.
//
// What a stretch still needs is a set of node numbers there, and in a few places the order in which that set is walked
// through decides which value is worked out first, and so which instructions come out (trGen.flagWord, trGen.may). So
// this is CPython's set, as far as it is needed here: numbers of 0 and more, whose hash is the number itself, nothing
// is ever taken out. The order is that of the places in the table (Objects/setobject.c, the same since Python 3.7).

type trHashSet struct {
	tab []int32 // -1: free. As many as a power of two
	n   int
	old []int32 // (kept, to be used again)
}

// clear empties the set.
func (s *trHashSet) clear() { s.space(8) }

func (s *trHashSet) space(size int) {
	if cap(s.tab) < size {
		s.tab = make([]int32, size)
	}
	s.tab = s.tab[:size]
	for i := range s.tab {
		s.tab[i] = -1
	}
	s.n = 0
}

// add (set_add_entry, set_insert_clean).
func (s *trHashSet) add(x int32) {
	mask := len(s.tab) - 1
	i := int(x) & mask
	for more := int(x); ; {
		last := i
		if i+9 <= mask {
			last = i + 9
		}
		for j := i; j <= last; j++ {
			if s.tab[j] == x {
				return
			}
			if s.tab[j] < 0 {
				s.tab[j] = x
				s.n++
				if s.n*5 >= mask*3 {
					s.grow(s.n * 4)
				}
				return
			}
		}
		more >>= 5
		i = (i*5 + 1 + more) & mask
	}
}

// grow makes room for more than so many (set_table_resize).
func (s *trHashSet) grow(than int) {
	size := 8
	for size <= than {
		size *= 2
	}
	s.old = append(s.old[:0], s.tab...)
	s.space(size)
	for _, x := range s.old {
		if x >= 0 {
			s.add(x)
		}
	}
}

// merge adds all of o (set_merge).
func (s *trHashSet) merge(o *trHashSet) {
	if o.n == 0 {
		return
	}
	if (s.n+o.n)*5 >= (len(s.tab)-1)*3 {
		s.grow((s.n + o.n) * 2)
	}
	if s.n == 0 && len(s.tab) == len(o.tab) {
		copy(s.tab, o.tab)
		s.n = o.n
		return
	}
	for _, x := range o.tab {
		if x >= 0 {
			s.add(x)
		}
	}
}

// appendTo appends the numbers in the order of their places.
func (s *trHashSet) appendTo(l []int32) []int32 {
	for _, x := range s.tab {
		if x >= 0 {
			l = append(l, x)
		}
	}
	return l
}
