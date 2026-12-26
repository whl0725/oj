import axios from "../../utils/request.js"
const base_URL = "http://localhost:8000"
const logout_api = {
    submitlogoutform() {
        return axios.get("/utils/captcha/")
    },
}

export default logout_api;