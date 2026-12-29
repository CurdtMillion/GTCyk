"""Follow That Van • English script, in playback order."""
BW,YK,F='BIG WHISKERS','YELLOW KITTY','OFFICER FETCH'
SCENES={
'offer':[
(BW,'You ever been up before sunrise?'),
(YK,'Occasionally. Usually to throw up on the carpet.'),
(BW,'Charming.'),
(YK,'My human gets very excited about it.'),
(BW,'That van comes through here every morning. Same time. Same stops.'),
(YK,'And you think Finch got inside?'),
(BW,"I think he figured out something he wasn't supposed to."),
(YK,"So what's the plan?"),
(BW,'We follow it. Quietly. No unnecessary attention.'),
(YK,'Define unnecessary.'),
(BW,"We're going to have a problem, aren't we?")],
'stake':[(BW,"That's it."),(YK,"That's the van?"),(BW,'What were you expecting?'),(YK,'Something more sinister.'),(BW,"It's five forty-five in the morning. Give it time.")],
'food':[(YK,"He's feeding them."),(BW,'Looks that way.'),(YK,"Maybe we're following a perfectly nice man around because you're paranoid."),(BW,'Keep watching.')],
'trap':[(YK,"He didn't feed that one."),(BW,'No.'),(YK,'Whiskers...'),(BW,'I know.')],
'seal':[(YK,"There's something written on this."),(BW,"What's it say?"),(YK,'S... C... zero seventeen.'),(BW,'Take it with you.'),(YK,'You know what it means?'),(BW,'I said take it with you.')],
'law':[(F,'Good morning, citizens!'),(F,'Oh, I recognize you.'),(YK,"We've never met."),(F,'I was speaking to the gentleman fleeing the scene.'),(F,'Is that department property?'),(YK,"It's garbage."),(F,'Garbage becomes department property when it has a number on it.')],
'home':[(YK,"You could've mentioned the giant dog."),(BW,'You seemed busy.'),(YK,'You knew what that number meant.'),(YK,'Whiskers.'),(BW,'Second Chances.'),(YK,"What's that?"),(BW,'Supposed to be a good thing.'),(YK,'Supposed to be?'),(BW,'There used to be more of us around here, Princess.'),(BW,'A lot more.')]
}

LESSON=["Oh, good. I was afraid we'd have to do something dangerous.",
        'You sure you want me practicing on you?', 'Whiskers... whose collar was this?']
SCENES['practice']=[(BW,'Keep an eye out for a white van. Especially around dawn.'),
                    (YK,LESSON[0]),(BW,"If that dog asks, you never saw me."),(YK,LESSON[1])]
SCENES['gift']=[(YK,LESSON[2]),(BW,"He could've had a new one. He wore this one for six years."),
                (BW,'When that van comes back, we follow it. Together.')]
