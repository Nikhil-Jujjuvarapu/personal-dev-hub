def reverse_string(s:str)->str:
    chars = list(s)
    l= 0
    r = len(s)-1
    while l<r:
        chars[l],chars[r]=chars[r],chars[l]
        l+=1
        r-=1
    return "".join(chars)

print(reverse_string("Nikhil"))

'''
Time Complexity - O(n)
Space Complexity - O(n)
'''
