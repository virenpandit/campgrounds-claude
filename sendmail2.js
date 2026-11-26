// Usage: sendmail.js from@address to@address Subject Body

for (let j = 0; j < process.argv.length; j++) {
    // console.log(j + ' -> ' + (process.argv[j]));
}

var nodemailer = require('nodemailer');

var readlineSync = require('readline-sync');

// var passwd = readlineSync.question('Password for virenpanditbot@gmail.com: ', {
//   hideEchoBack: true // The typed text on screen is hidden by `*` (default).
// });

var transporter = nodemailer.createTransport({
 service: 'gmail',
 auth: {
        user: 'virenpanditbot@gmail.com',
        pass: 'v1renp1nd1t123'
    }
});

if (process.argv[2] && process.argv[2] && process.argv[2] && process.argv[2]) {
	var mailOptions = {
	  from: 'virenpanditbot@gmail.com', // sender address
	  to: 'virenpandit@gmail.com', // list of receivers
	  subject: process.argv[2], // Subject line
	  html: process.argv[3] // plain text body
	};


	transporter.sendMail(mailOptions, function (err, info) {
	   if(err) {
	     console.log("Failed to send email!");
		 console.log(err)
	   }
	   else {
	     console.log("OK >>> Mail notification sent.");
		 // console.log(info);
	   }
	});
} else {
	console.log("Not enough parameters: Usage: sendmail2.js <Subject> <Body>");
}
