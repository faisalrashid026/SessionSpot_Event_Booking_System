<?php
declare(strict_types=1);
// Fictional educational fixtures only. No real identities, events or credentials.
function demo_id(string $kind,string $key): string { return substr(hash('sha256','sessionspot-demo-v1|'.$kind.'|'.$key),0,32); }
function demo_accounts(): array {
    return [
        'admin'=>['Jordan Ellis','Admin','Organizer'],
        'attendee'=>['Alex Morgan','User','Attendee'],
        'attendee2'=>['Taylor Chen','User','Attendee'],
        'organizer'=>['Priya Shah','User','Organizer'],
        'education'=>['Maya Thompson','User','Organizer'],
        'business'=>['Elliot Brooks','User','Organizer'],
        'community'=>['Sam Rivera','User','Organizer'],
    ];
}
function demo_organizations(): array {
    return [
        'education'=>['Westbridge Learning Collective','University / Educational institution','https://westbridge.example.test','A fictional educational organization connecting students with practical workshops, mentoring and career exploration. Our demonstration programme welcomes learners at every stage.'],
        'business'=>['The Foundry Business Collective','Business / Company','https://foundry.example.test','A fictional network of small-business founders, independent professionals and aspiring entrepreneurs. Demonstration sessions explore collaboration, responsible technology and useful business skills.'],
        'community'=>['Riverside Community Studio','Community organization','https://riverside.example.test','A fictional volunteer-led community studio celebrating local creativity, shared skills and inclusive neighbourhood gatherings. All venues and programmes are educational illustrations.'],
    ];
}
function demo_events(): array {
    // key, title, owner, organization, category, offset, time, status, venue,
    // descriptive content, poster headline, palette, ticket [key,name,CAD,capacity].
    return [
      ['summit','Innovation Summit','business','business','Business',3,'9:00 AM – 5:00 PM','Published','City Convention Studio','Explore responsible innovation through short talks, small-group challenges and conversations with fictional founders and designers. Bring an idea, meet collaborators and leave with a practical next step.','Big ideas.\nReal connections.','violet',[['general','General admission',25,48],['student','Student ticket',10,20],['vip','VIP roundtable',65,10]]],
      ['career','Design Your Future: Career Fair','education','education','Education',5,'10:00 AM – 3:00 PM','Published','Westbridge Campus, Main Hall','Meet fictional employers and explore possible career paths in a welcoming learning environment. Practice introducing yourself, review a sample portfolio and join short career-planning clinics.','Your next\nchapter.','sage',[['general','General admission',0,60],['student','Student pass',0,40]]],
      ['coffee','Founders & Coffee','business','business','Business',7,'8:30 AM – 10:30 AM','Published','The Foundry, Conversation Room','An intimate fictional founder breakfast about first customers, everyday business decisions and sustainable growth. This small-format demonstration is fully booked so instructors can inspect sold-out behaviour.','Good coffee.\nGreat company.','peach',[['general','Coffee table',15,3],['vip','Founder spotlight',25,1]]],
      ['market','Neighbourhood Makers Market','community','community','Community',9,'11:00 AM – 4:00 PM','Published','Riverside Park, East Pavilion','Celebrate fictional makers, small creative businesses and community connections. Explore illustrative craft stalls, meet neighbours and discover how shared spaces support local creativity.','Made local.\nLoved by all.','blue',[['general','Market entry',0,80]]],
      ['speaking','Public Speaking Workshop','organizer',null,'Education',11,'2:00 PM – 4:00 PM','Published','Westbridge Learning Room','Build confidence with short speaking exercises, supportive feedback and practical storytelling techniques. No prior experience is needed for this fictional, participation-focused workshop.','Find your voice.\nOwn the room.','lavender',[['general','Workshop seat',0,25]]],
      ['creative','Creative Ideas Workshop','community','community','Arts & culture',13,'1:00 PM – 4:00 PM','Published','Riverside Studio, Makers Room','Turn a small observation into a creative concept using sketching, discussion and quick prototypes. A fictional facilitator guides friendly exercises suitable for new and experienced creatives.','Make space\nfor possibility.','rose',[['general','Creative session',12.5,24],['student','Student session',0,12]]],
      ['network','Business Networking Evening','business','business','Business',15,'6:00 PM – 8:30 PM','Published','The Foundry, Atrium','Exchange ideas with fictional professionals and practise thoughtful networking. Guided introductions and small discussion circles make it easy to connect without a formal sales pitch.','Meet people.\nBuild momentum.','ink',[['general','Evening admission',20,32],['vip','Hosted networking table',45,8]]],
      ['skills','Community Skills Exchange','community','community','Community',17,'10:00 AM – 1:00 PM','Published','Riverside Community Hall','Share a useful skill and learn something new in this fictional community exchange. Sessions cover everyday repair, beginner photography and collaborative learning, with time for conversation.','A little skill.\nA lot to share.','sage',[['general','Exchange pass',0,30]]],
      ['bootcamp','Web Development Bootcamp','organizer',null,'Education',20,'9:30 AM – 4:30 PM','Published','Digital Learning Lab','Build a small accessible webpage using HTML, CSS and JavaScript. This fictional hands-on bootcamp combines guided exercises, peer feedback and practical advice on testing your work.','Build the web.\nStart here.','blue',[['general','General admission',35,24],['student','Student ticket',15,16],['vip','Mentor clinic',65,6]]],
      ['preparation','Student Career Preparation Workshop','education','education','Education',23,'10:00 AM – 12:30 PM','Published','Westbridge Campus, Careers Studio','Prepare a clear introduction, review a fictional resume and practise common interview questions. This demonstration workshop focuses on approachable steps for students planning their next opportunity.','Ready for\nwhat comes next.','peach',[['general','Student workshop',0,40]]],
      ['arts','Local Arts Exhibition','community','community','Arts & culture',-12,'12:00 PM – 5:00 PM','Published','Riverside Gallery, North Room','A fictional past exhibition of illustration, print and small sculpture. Historical reservations demonstrate how SessionSpot preserves ticket names, prices and booking records after an event ends.','Small works.\nBig perspectives.','rose',[['general','Gallery admission',8,30],['student','Student admission',0,20]]],
      ['technology','Technology and Entrepreneurship Meetup','business','business','Business',26,'5:30 PM – 7:30 PM','Draft','The Foundry, Ideas Lab','A fictional draft event exploring how technology can support a thoughtful first business. The agenda is still being prepared; it intentionally remains private to its organizer and administrators.','Ideas become\nwhat you make.','lavender',[['general','Meetup seat',10,30],['student','Student seat',0,10]]],
      ['last-seat','Last Seat Lab: Concurrency Demo','education','education','Education',6,'11:00 AM – 12:00 PM','Published','Westbridge Campus, Database Lab','A dedicated fictional concurrency demonstration. Two of three seats are reserved initially, leaving exactly one. Use two independent attendee sessions to demonstrate that only one final reservation can succeed.','One last seat.\nTwo requests.','violet',[['general','Final-seat demonstration',0,3]]],
      ['open-house','Community Open House','community','community','Community',14,'1:00 PM – 3:00 PM','Archived','Riverside Community Studio','A fictional cancelled open house retained for historical demonstration. Its reservation is cancelled and consumes no inventory. Restoring the event must not revive cancelled bookings.','Plans change.\nHistory stays.','ink',[['general','Open-house entry',0,20]]],
    ];
}
function demo_bookings(): array {
    // attendee, event key, quantities, cancelled?; stable position is its fixture identity.
    return [
      ['attendee','summit',['general'=>2,'student'=>1],false],
      ['attendee','career',['student'=>2],false],
      ['attendee','speaking',['general'=>1],false],
      ['attendee','bootcamp',['student'=>1],false],
      ['attendee','arts',['general'=>2],false],
      ['attendee','creative',['general'=>1],true],
      ['attendee','coffee',['general'=>2],false],
      ['attendee','last-seat',['general'=>1],false],
      ['attendee','open-house',['general'=>1],true],
      ['attendee','skills',['general'=>1],false],
      ['attendee2','summit',['vip'=>1],false],
      ['attendee2','coffee',['general'=>1,'vip'=>1],false],
      ['attendee2','career',['general'=>1],false],
      ['attendee2','market',['general'=>2],false],
      ['attendee2','skills',['general'=>1],false],
      ['attendee2','arts',['student'=>1],false],
      ['attendee2','last-seat',['general'=>1],false],
      ['organizer','summit',['general'=>1],false],
      ['organizer','network',['general'=>1],false],
      ['organizer','arts',['general'=>1],false],
      ['education','summit',['student'=>1],false],
      ['education','skills',['general'=>1],false],
      ['business','career',['general'=>1],false],
      ['business','creative',['general'=>1],false],
      ['community','summit',['general'=>1],false],
      ['community','network',['vip'=>1],false],
      ['admin','speaking',['general'=>1],false],
    ];
}
