import axios from "../../utils/request.js"
const register_api = {
    submitregisterform(from) {
        return axios.post("/user/register/", from)
    },
    Captcha(){
        return axios.get("/utils/captcha/")
    }
}

export default register_api;